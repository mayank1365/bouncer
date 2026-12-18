#!/usr/bin/env python3
"""Support-inbox triage for Kelvin Home Appliances (sample data is invented).

Reads data/client-inbox.json and, for every email, decides ONE of:

  draft     - safe to answer from the ticket record; a reply is prepared.
  human     - a person must decide or act; we say who, and why.
  no_reply  - not a customer email (vendor, sales pitch); do not answer it.

Design rule: rules decide the action, never a language model. A risk flag
(safety, legal, conduct, ID numbers, repeat contact) always beats a draft.
Drafts contain only facts copied from the matched ticket row. Standard library
only, no network, no API keys:  python3 triage.py
"""
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "client-inbox.json"
OUT = ROOT / "out"

# --------------------------------------------------------------------------
# Personal data: masked in every output file and never placed in a draft.
# --------------------------------------------------------------------------
AADHAAR_RE = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+91[\s-]?)?\d{5}[\s-]?\d{5}(?!\d)")


def mask_pii(text):
    text = AADHAAR_RE.sub("[ID NUMBER REMOVED]", text)
    return PHONE_RE.sub("[PHONE REMOVED]", text)


# --------------------------------------------------------------------------
# Ticket references. Only an exact SR + 5 digits is a match. Anything that
# looks like a ticket but isn't (e.g. SR-4011) is NEVER guessed at.
# --------------------------------------------------------------------------
TICKET_RE = re.compile(r"\bSR[-\s]?(\d{5})(?!\d)", re.I)
MALFORMED_TICKET_RE = re.compile(r"\bSR[-\s]?(\d{1,4}|\d{6,})(?!\d)", re.I)
ORDER_RE = re.compile(r"\bKH-\d{5}\b", re.I)


def extract_tickets(text):
    """Return (exact ticket ids, malformed ticket-like strings)."""
    exact = []
    for m in TICKET_RE.finditer(text):
        tid = "SR-" + m.group(1)
        if tid not in exact:
            exact.append(tid)
    malformed = [m.group(0) for m in MALFORMED_TICKET_RE.finditer(text)]
    return exact, malformed


# --------------------------------------------------------------------------
# Risk and category signals.
# --------------------------------------------------------------------------
SAFETY_RE = re.compile(
    r"burning|smell(?:s|ing)? of|smoke|smoking|sparks?|sparking|short[- ]?circuit"
    r"|electric(?:al)? shock|gas leak|\bfire\b|melt(?:ed|ing)", re.I)
LEGAL_RE = re.compile(r"consumer forum|consumer court|lawyer|legal (?:action|notice)|\bpolice\b", re.I)
CONDUCT_RE = re.compile(
    r"\brude\b|misbehav\w*|abus\w*|harass\w*|\bbribe\b|extra\s+in\s+cash|\bin cash\b"
    r"|asked for (?:₹|rs\.?|inr)\s*\d+", re.I)
ID_RE = re.compile(r"aadhaar|aadhar|\bPAN\b|\b\d{4}\s\d{4}\s\d{4}\b", re.I)
ANGER_RE = re.compile(r"\b(?:third|3rd)\b|disappointed|unacceptable|worst|fed up", re.I)
VENDOR_RE = re.compile(r"payment reminder|kindly arrange payment|overdue by \d+ days", re.I)
SPAM_RE = re.compile(r"would love \d+ minutes|cut your .{0,40}by \d+%|book a demo", re.I)
REFUND_RE = re.compile(r"\brefund\b|money back", re.I)
CANCEL_RE = re.compile(r"\bcancel\b", re.I)
INSTALL_RE = re.compile(r"\binstall(?:ation)?\b", re.I)
HINGLISH_RE = re.compile(
    r"\b(?:kab|aayega|hoga|batao|bhaiya|mera|kal se|hain|karo|karna|nahi|kya)\b", re.I)

IST_NOTE = "+05:30"


def parse_dt(s):
    return datetime.fromisoformat(s)


def fmt_date(d):
    # "Sat 12 Dec 2026" - an absolute date, never just "tomorrow"
    return d.strftime("%a %d %b %Y").replace(" 0", " ")


def fmt_asof(dt):
    return f"{dt:%d %b, %-I:%M} " + ("am" if dt.hour < 12 else "pm")


def fmt_slot(slot):
    start, end = slot.split("-")

    def h(t):
        hh, mm = map(int, t.split(":"))
        suffix = "am" if hh < 12 else "pm"
        return f"{hh % 12 or 12}:{mm:02d} {suffix}"

    return f"{h(start)} - {h(end)}"


def slot_bounds(ticket, tz_like):
    """Start/end datetimes of a ticket's visit slot, in the same tz as tz_like."""
    start_s, end_s = ticket["slot"].split("-")
    base = ticket["visit_date"]
    tz = tz_like.tzinfo
    start = datetime.fromisoformat(f"{base}T{start_s}:00").replace(tzinfo=tz)
    end = datetime.fromisoformat(f"{base}T{end_s}:00").replace(tzinfo=tz)
    return start, end


# --------------------------------------------------------------------------
# Draft templates. Facts only; no promises we cannot keep (no ETAs, no callbacks).
# --------------------------------------------------------------------------
SIGN_EN = "Kelvin Home Appliances Customer Care"

TEMPLATES = {
    "scheduled": {
        "en": ("Hello,\n\nThank you for writing to us. As per our records (updated {asof}), "
               "your service request {tid} for your {product} is scheduled for {date}, "
               "between {slot}.\n\nIf you need anything else, just reply to this email.\n\n" + SIGN_EN),
        "hi": ("Namaste,\n\nHumare records ({asof} tak ke) ke anusaar aapka service request {tid} "
               "({product}) {date} ko {slot} ke beech scheduled hai.\n\n"
               "Aur madad chahiye to is email ka reply kar dijiye.\n\n" + SIGN_EN),
    },
    "awaiting_part": {
        "en": ("Hello,\n\nThank you for writing to us. As per our records (updated {asof}), "
               "your service request {tid} for your {product} is waiting for a spare part, "
               "so a visit date has not been fixed yet. We are sorry we cannot give you a date "
               "today.\n\n" + SIGN_EN),
        "hi": ("Namaste,\n\nHumare records ({asof} tak ke) ke anusaar aapka service request {tid} "
               "({product}) ek spare part ka intezaar kar raha hai, isliye visit ki date abhi "
               "tay nahi hui hai. Abhi date na de paane ke liye hum maafi chahte hain.\n\n" + SIGN_EN),
    },
    "clarify_ticket": {
        "en": ("Hello,\n\nThank you for writing to us. We could not find a service request "
               "matching \"{raw}\". Service request numbers look like SR-12345 (SR followed by "
               "5 digits). Could you please reply with the full number from your booking "
               "confirmation?\n\n" + SIGN_EN),
        "hi": ("Namaste,\n\nHum \"{raw}\" se match karta hua service request nahi dhoondh paaye. "
               "Service request number SR-12345 jaisa hota hai (SR ke baad 5 ank). Kripya apni "
               "booking confirmation se poora number reply mein bhej dein.\n\n" + SIGN_EN),
    },
}


def render(kind, lang, **kw):
    return TEMPLATES[kind][lang].format(**kw)


# --------------------------------------------------------------------------
# Core decision.
# --------------------------------------------------------------------------
def load(path=DATA):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    export = raw["open_tickets_export"]
    tickets = {t["ticket"]: t for t in export["tickets"]}
    asof = parse_dt(export["exported_at"])
    return raw["inbox"], tickets, asof


def decide(msg, tickets, asof, prior_by_ticket):
    """Classify one message. prior_by_ticket maps ticket -> earlier message count."""
    text = f"{msg['subject']}\n{msg['body']}"
    received = parse_dt(msg["received"])
    lang = "hi" if HINGLISH_RE.search(text) else "en"
    exact, malformed = extract_tickets(text)
    flags = []

    res = {
        "id": msg["id"], "received": msg["received"], "subject": msg["subject"],
        "language": "hinglish" if lang == "hi" else "english",
        "category": "unclear", "action": "human", "priority": "normal",
        "route_to": "Support agent", "reason": "", "risk_flags": flags,
        "ticket": None, "ticket_record": None, "draft": None,
        "masked_body": mask_pii(msg["body"]),
    }

    def done(category, action, route, reason, priority="normal"):
        res.update(category=category, action=action, route_to=route,
                   reason=reason, priority=priority)
        return res

    # 1. Safety / legal / conduct / ID numbers - these always beat a draft.
    if ID_RE.search(text):
        flags.append("contains_id_number")
    if SAFETY_RE.search(text):
        flags.append("product_safety")
    if LEGAL_RE.search(text):
        flags.append("legal_threat")
    if CONDUCT_RE.search(text):
        flags.append("technician_conduct")
    if ANGER_RE.search(text):
        flags.append("repeat_or_angry_tone")

    if len(exact) == 1:
        res["ticket"] = exact[0]
        res["ticket_record"] = tickets.get(exact[0])

    if "product_safety" in flags:
        return done("safety", "human", "Safety / quality desk (same day)",
                    "Message describes a possible product safety hazard (smell, smoke, sparks "
                    "or similar). A person must tell the customer what to do and decide on a "
                    "visit or replacement." + ("" if exact else " No ticket exists yet."),
                    "urgent")
    if "technician_conduct" in flags:
        return done("conduct_complaint", "human", "Senior support / field-service manager",
                    "Alleges technician misconduct (e.g. asking for cash). Needs investigation "
                    "and a human reply; an automated answer could make things worse.", "urgent")
    if "legal_threat" in flags:
        return done("escalation", "human", "Senior support / escalations",
                    "Customer threatens legal or consumer-forum action. Needs a senior person."
                    + (f" {res['ticket']} is closed in the export although the customer says "
                       "the fault is back, so it likely needs reopening."
                       if res["ticket_record"] and res["ticket_record"]["status"] == "closed"
                       else ""), "urgent")
    if "contains_id_number" in flags:
        return done("id_documents", "human", "Warranty documents team",
                    "Customer emailed a government ID number. Do not send this to a model or "
                    "quote it back; staff should handle it under your ID-document policy.")

    # 2. Not customers.
    if VENDOR_RE.search(text):
        return done("vendor_invoice", "no_reply", "Accounts payable",
                    "Supplier payment reminder, not a customer. Forward to Accounts.", "low")
    if SPAM_RE.search(text):
        return done("sales_pitch", "no_reply", "None (discard)",
                    "Unsolicited sales pitch.", "low")

    # 3. Needs systems we have no data from, or an action a human must take.
    if REFUND_RE.search(text):
        order = ORDER_RE.search(text)
        res["order"] = order.group(0).upper() if order else None
        return done("refund", "human", "Refunds team",
                    "Refund question. The ticket export has no order or refund data, so we "
                    "cannot state a status.")
    if CANCEL_RE.search(text) and exact:
        return done("cancellation", "human", "Field-service dispatch",
                    "Cancelling a booking is an action in the field-service system, and the "
                    "email carries no proof the sender owns the ticket.")
    if INSTALL_RE.search(text) and not exact:
        return done("installation_enquiry", "human", "Installation desk",
                    "Installation of a product bought elsewhere (Amazon). We do not know your "
                    "policy for this, so we will not guess.")

    # 4. Ticket status questions.
    if len(exact) > 1:
        return done("status", "human", "Support agent",
                    f"Mentions several tickets ({', '.join(exact)}); not safe to pick one.")
    if not exact:
        if malformed:
            raw = malformed[0]
            res["draft"] = render("clarify_ticket", lang, raw=raw)
            return done("ticket_not_recognised", "draft", "Support agent (approve)",
                        f"\"{raw}\" is not a valid ticket number. We do not guess which ticket "
                        "was meant (a near-miss number could belong to someone else); we ask instead.")
        return done("unclear", "human", "Support agent",
                    "No ticket number and no recognised request type.")

    tid = exact[0]
    rec = tickets.get(tid)
    prior = prior_by_ticket.get(tid, 0)
    prior_by_ticket[tid] = prior + 1

    if rec is None:
        return done("status", "human", "Support agent",
                    f"{tid} is not in the export (taken {asof:%d %b %H:%M}). It may be new, "
                    "closed or mistyped; an agent must look it up in the live system.")

    if prior >= 1:
        flags.append("repeat_contact")
    tone_urgent = "repeat_or_angry_tone" in flags or prior >= 2

    status = rec["status"]
    if status == "closed":
        return done("status", "human", "Support agent",
                    f"{tid} is closed in the export; the customer is writing about it, so "
                    "check whether it needs reopening.")
    if status == "unassigned":
        return done("status", "human", "Field-service dispatch",
                    f"{tid} has no technician assigned and no date. Dispatch must assign one; "
                    "the customer says they have waited since yesterday.", "urgent")
    if status == "awaiting_documents":
        return done("status", "human", "Warranty documents team",
                    f"{tid} is waiting for customer documents.")

    if status == "scheduled":
        start, end = slot_bounds(rec, received)
        if received >= start:
            flags.append("slot_started")
            return done("status", "human", "Field-service dispatch (call the technician now)",
                        f"{tid} slot is {rec['visit_date']} {rec['slot']} and the email arrived "
                        f"at {received:%H:%M}, inside or after it. The 07:00 export cannot say "
                        "whether the technician came.", "urgent")
        # Customer's own assumption about the day must match the record.
        day_words = {"tomorrow": 1, "today": 0}
        for word, delta in day_words.items():
            if re.search(rf"\b{word}\b", text, re.I):
                expected = (received + timedelta(days=delta)).date().isoformat()
                if rec["visit_date"] != expected:
                    flags.append("date_mismatch")
                    return done("status", "human", "Field-service dispatch",
                                f"Customer says '{word}' but the record says {rec['visit_date']}.")

    if prior >= 1:
        return done("status", "human", "Support agent",
                    f"Customer has already written about {tid} {prior} time(s) today. The "
                    "first answer evidently did not settle it, so a person should reply.",
                    "urgent" if tone_urgent else "normal")

    if status == "scheduled":
        d = datetime.fromisoformat(rec["visit_date"])
        res["draft"] = render("scheduled", lang, tid=tid, product=rec["product"],
                              date=fmt_date(d), slot=fmt_slot(rec["slot"]),
                              asof=fmt_asof(asof))
        return done("status", "draft", "Support agent (approve)",
                    f"Exact ticket match, status scheduled, visit not yet started at "
                    f"{received:%H:%M}, no risk flags.")
    if status == "awaiting_part":
        res["draft"] = render("awaiting_part", lang, tid=tid, product=rec["product"],
                              asof=fmt_asof(asof))
        return done("status", "draft", "Support agent (approve)",
                    "Exact ticket match, waiting for a part, no date exists to quote.")

    return done("status", "human", "Support agent", f"Unhandled ticket status '{status}'.")


def run(path=DATA):
    inbox, tickets, asof = load(path)
    prior = {}
    results = [decide(m, tickets, asof, prior)
               for m in sorted(inbox, key=lambda m: m["received"])]
    return results, asof


# --------------------------------------------------------------------------
# Output.
# --------------------------------------------------------------------------
def write_outputs(results, asof):
    OUT.mkdir(exist_ok=True)
    (OUT / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    counts = {a: sum(r["action"] == a for r in results) for a in ("draft", "human", "no_reply")}
    urgent = [r for r in results if r["priority"] == "urgent"]
    lines = [
        f"# Inbox triage - sample day ({len(results)} emails)",
        "",
        f"Ticket data as of {asof:%d %b %Y %H:%M} IST. Personal data is masked.",
        "",
        f"- **{counts['draft']} drafts** ready for one-click approval",
        f"- **{counts['human']} for a person** ({len(urgent)} urgent)",
        f"- **{counts['no_reply']} not customers** (no reply)",
        "",
        "| id | action | priority | category | route to | ticket |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['id']} | {r['action']} | {r['priority']} | {r['category']} "
                     f"| {r['route_to']} | {r['ticket'] or '-'} |")
    lines.append("")
    for r in results:
        lines += [
            f"## {r['id']} - {r['subject']}",
            f"*{r['received']} - {r['language']}* - **{r['action'].upper()}** "
            f"({r['priority']}) -> {r['route_to']}",
            "",
            f"> {r['masked_body']}",
            "",
            f"**Why:** {r['reason']}",
        ]
        if r["risk_flags"]:
            lines.append(f"**Flags:** {', '.join(r['risk_flags'])}")
        if r["draft"]:
            lines += ["", "**Draft reply:**", "", "```", r["draft"], "```"]
        lines.append("")
    (OUT / "review.md").write_text("\n".join(lines), encoding="utf-8")
    return counts


def main():
    results, asof = run()
    counts = write_outputs(results, asof)
    for r in results:
        print(f"{r['id']}  {r['action']:<8} {r['priority']:<6} {r['category']:<22} "
              f"{r['ticket'] or '-'}")
    print(f"\n{counts['draft']} draft / {counts['human']} human / {counts['no_reply']} no_reply"
          f"  ->  out/results.json, out/review.md")


if __name__ == "__main__":
    sys.exit(main())
