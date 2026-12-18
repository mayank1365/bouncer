# Bouncer

**Decides which support emails are safe to answer automatically, and sends the rest to the right person.**

![tests](https://github.com/YOUR-USERNAME/bouncer/actions/workflows/test.yml/badge.svg)

**[See the decision for all 24 sample emails →](out/review.md)**  ·  **[Note to the client →](NOTE_TO_CLIENT.md)**

## About

A home-appliance company gets about 1,800 support emails a week and three people reply to them.
They asked for AI to reply to every one automatically. Reading a day of their real inbox showed why that
would go wrong: one email reports a microwave smelling of burning plastic, another says a technician asked for
cash, another threatens the consumer forum, and one contains a government ID number.

Bouncer is the part that has to be right before any AI writes a word. For each email it decides:

| Decision | Meaning |
|---|---|
| `draft` | Safe to answer from the ticket record. A reply is prepared for one-click approval. |
| `human` | A person must decide or act. Bouncer names the team and gives the reason. |
| `no_reply` | Not a customer (supplier invoice, sales pitch). |

Everything here uses invented data. No API key, no network, standard library only.

## Run it

```bash
python3 triage.py          # reads data/client-inbox.json, writes out/results.json and out/review.md
python3 -m unittest        # 12 tests
```

Needs Python 3.11 or newer. Nothing to install.

## Result on the sample day (24 emails)

| Outcome | Count | Emails |
|---|---|---|
| Draft reply, ready to approve | 9 | m01 m05 m09 m10 m12 m14 m17 m19 m24 |
| A person handles it | 13 | 5 urgent: m03 m04 m11 m15 m20 |
| Not a customer | 2 | m06 supplier invoice, m16 sales pitch |

### Example: a safe email gets a draft

> *"My service SR-40144 - is it confirmed for tomorrow?"*

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service
request SR-40144 for your Split AC is scheduled for Sat 12 Dec 2026, between 2:00 pm - 5:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

### Example: a risky email gets no draft

> *"The microwave started smelling of burning plastic while heating milk and the display went off..."*

`HUMAN` · urgent · routed to the Safety / quality desk · flag: `product_safety`.
No automatic reply is written, because the customer needs a person to tell them what to do.

## How it decides

Rules run in this order. An earlier rule always wins.

1. **Risk first.** Product safety, legal threats, technician misconduct and ID numbers always go to a person. A risk flag overrides any draft.
2. **Not a customer** goes to Accounts or is dropped.
3. **Needs data or an action we don't have** (refunds, cancellations, installing a product bought elsewhere) goes to a person.
4. **Ticket status questions.** Only an exact `SR-` plus 5 digits matches a ticket, and `sr 40133` is normalised to `SR-40133`. Then:
   - ticket not in the export (m21), closed (m03, m20) or unassigned (m04): a person;
   - the visit slot had already started when the email arrived (m15): urgent, a person;
   - the customer's "tomorrow" is checked against the record, using the date the email was sent;
   - a second email about the same ticket (m07, m22): a person, because the first answer clearly didn't settle it;
   - otherwise a draft built only from the ticket row, with absolute dates and "as per our records (updated ...)".
5. **A near-miss ticket number is never guessed.** `SR-4011` (m14) is one digit from real tickets, and guessing would tell a stranger about someone else's visit. The draft asks for the full number.

Drafts never promise a time or a callback. Hinglish emails get a Hinglish draft (m24). ID and phone numbers are masked in every output file.

## Project layout

```
triage.py                  the decision logic and output writer
data/client-inbox.json     sample inbox + ticket export (invented)
tests/test_triage.py       12 tests
out/review.md              readable decision for each email
out/results.json           the same, machine-readable
NOTE_TO_CLIENT.md          what was built, pushback, next steps
```

## How I checked it

- I read all 24 emails by hand first and listed what was odd before writing code.
- Each outcome in `out/review.md` was checked against that reading.
- The tests check the **cause** of a decision, not just the outcome. My first version passed with the safety rule turned off, because the email fell through to "human" for the wrong reason. Now switching off any one of the four risk rules makes a test fail.

## Limits

- The rules are keyword matches written while looking at 24 emails. They will miss wordings I haven't seen. The first thing I'd change is to have a model classify and flag risk, with these rules kept underneath as a safety floor, and to measure both on a week of real mail.
- The ticket export is a 7:00 am snapshot and every email arrived later. In production this must be a live lookup.
- Bouncer doesn't connect to a mailbox or send anything. It is the decision layer only.
- The inbox has no sender field, so it can't check that the sender owns the ticket. "Same ticket" stands in for "same customer".
- 9 of 24 is one small sample, not a forecast.

## What's next

1. Run in draft-only mode for two weeks. The team approves or edits each draft, and we track how often they edit.
2. Switch on auto-send for one category only (scheduled-visit status questions), if edits are rare.
3. Add a model for classification and Hinglish wording, behind the existing rules.
4. Connect to the live mailbox and ticket system.
