import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import triage  # noqa: E402


class TicketExtraction(unittest.TestCase):
    def test_exact_and_normalised(self):
        self.assertEqual(triage.extract_tickets("sr 40133 kab hoga")[0], ["SR-40133"])
        self.assertEqual(triage.extract_tickets("Ticket SR-40112.")[0], ["SR-40112"])

    def test_short_ticket_is_never_matched(self):
        exact, malformed = triage.extract_tickets("SR-4011 status please")
        self.assertEqual(exact, [])           # must NOT become SR-40112 or any other
        self.assertEqual(malformed, ["SR-4011"])


class SampleInbox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        results, _ = triage.run()
        cls.by_id = {r["id"]: r for r in results}

    def test_all_24_messages_have_an_outcome(self):
        self.assertEqual(len(self.by_id), 24)
        for r in self.by_id.values():
            self.assertIn(r["action"], {"draft", "human", "no_reply"})
            self.assertTrue(r["reason"])

    def test_risky_messages_never_get_a_draft(self):
        # m03 legal threat, m08 ID number, m11 safety, m20 cash demand,
        # m15 slot already running + third mail
        # Check the CAUSE too, not just the outcome: a risky email that
        # lands in "human" only by falling through would pass silently.
        expected = {"m03": ("escalation", "legal_threat"),
                    "m08": ("id_documents", "contains_id_number"),
                    "m11": ("safety", "product_safety"),
                    "m20": ("conduct_complaint", "technician_conduct")}
        for mid, (category, flag) in expected.items():
            r = self.by_id[mid]
            self.assertEqual(r["action"], "human", mid)
            self.assertEqual(r["category"], category, mid)
            self.assertIn(flag, r["risk_flags"], mid)
            self.assertIsNone(r["draft"], mid)
        r = self.by_id["m15"]
        self.assertEqual((r["action"], r["priority"]), ("human", "urgent"))
        self.assertIsNone(r["draft"])

    def test_non_customers_get_no_reply(self):
        self.assertEqual(self.by_id["m06"]["action"], "no_reply")
        self.assertEqual(self.by_id["m16"]["action"], "no_reply")

    def test_unknown_ticket_gets_no_invented_date(self):
        r = self.by_id["m21"]                 # SR-40160 is not in the export
        self.assertEqual(r["action"], "human")
        self.assertIsNone(r["ticket_record"])
        self.assertIsNone(r["draft"])

    def test_closed_and_unassigned_tickets_are_not_answered_automatically(self):
        for mid in ("m03", "m04", "m20"):
            self.assertIsNone(self.by_id[mid]["draft"], mid)

    def test_tomorrow_is_resolved_from_the_email_date_and_written_as_a_date(self):
        r = self.by_id["m17"]                 # sent 11 Dec, SR-40144 visits 12 Dec 2-5pm
        self.assertEqual(r["action"], "draft")
        self.assertIn("12 Dec 2026", r["draft"])
        self.assertIn("2:00 pm", r["draft"])

    def test_repeat_contact_goes_to_a_person(self):
        self.assertEqual(self.by_id["m01"]["action"], "draft")   # first mail
        self.assertEqual(self.by_id["m07"]["action"], "human")   # second mail
        self.assertEqual(self.by_id["m12"]["action"], "draft")
        self.assertEqual(self.by_id["m22"]["action"], "human")

    def test_hinglish_gets_hinglish_draft(self):
        self.assertEqual(self.by_id["m24"]["language"], "hinglish")
        self.assertIn("Namaste", self.by_id["m24"]["draft"])

    def test_outputs_contain_no_id_or_phone_numbers(self):
        triage.write_outputs(*triage.run())
        blob = (triage.OUT / "results.json").read_text() + (triage.OUT / "review.md").read_text()
        self.assertNotIn("4521 8890 1234", blob)
        self.assertNotIn("90000 11223", blob)

    def test_every_draft_matches_the_ticket_row(self):
        tickets = {t["ticket"]: t for t in json.loads(triage.DATA.read_text())
                   ["open_tickets_export"]["tickets"]}
        for r in self.by_id.values():
            if r["draft"] and r["ticket"]:
                self.assertIn(r["ticket"], r["draft"])
                self.assertIn(tickets[r["ticket"]]["product"], r["draft"])


if __name__ == "__main__":
    unittest.main()
