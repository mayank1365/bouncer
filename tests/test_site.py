import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_site  # noqa: E402


class SitePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = build_site.build().read_text(encoding="utf-8")

    def test_every_email_is_on_the_page(self):
        self.assertEqual(self.html.count("<details"), 24)

    def test_no_personal_numbers_on_the_page(self):
        self.assertNotIn("4521 8890 1234", self.html)
        self.assertNotIn("90000 11223", self.html)

    def test_email_text_is_escaped(self):
        r = {"id": "x1", "subject": "<script>alert(1)</script>", "action": "human",
             "priority": "normal", "masked_body": "<img src=x onerror=alert(1)>",
             "reason": "a & b", "route_to": "<b>team</b>", "risk_flags": ["<f>"], "draft": None}
        out = build_site.card(r)
        self.assertNotIn("<script>alert", out)
        self.assertNotIn("<img", out)
        self.assertNotIn("<b>team", out)
        self.assertIn("&lt;script&gt;", out)


if __name__ == "__main__":
    unittest.main()
