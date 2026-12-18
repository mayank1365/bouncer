# Bouncer - support inbox triage for Kelvin Home Appliances (sample data is invented)

The client asked for AI to reply automatically to every email. This builds the
part that has to be right first: **decide, for each email, whether it is safe
to answer from the ticket record, and if not, who should handle it and why.**

```
python3 triage.py          # reads data/client-inbox.json, writes out/results.json + out/review.md
python3 -m unittest        # 12 tests
```

Python 3.11+, standard library only. No API key, no network.
Read **`out/review.md`** first: all 24 emails, the decision, the reason, and the draft.
The note to the client is in **`NOTE_TO_CLIENT.md`**.

## Result on the 24 sample emails

| Outcome | Count | Which |
|---|---|---|
| Draft reply (approve and send) | 9 | m01 m05 m09 m10 m12 m14 m17 m19 m24 |
| A person handles it | 13 | 5 urgent: m03 m04 m11 m15 m20 |
| Not a customer | 2 | m06 supplier invoice, m16 sales pitch |

## How it decides (order matters; earlier rules win)

1. **Risk first.** Product safety (m11), legal threat (m03), technician misconduct (m20) and
   government-ID numbers (m08) always go to a person. A risk flag overrides any draft.
2. **Not a customer** -> no reply, route to Accounts or discard.
3. **No data for it / needs an action** (refunds, cancellations, installation of a product bought elsewhere) -> person.
4. **Ticket status.** Only an exact `SR-` + 5 digits matches (`sr 40133` is normalised). Then:
   - not in the export (m21), closed (m03, m20), unassigned (m04) -> person;
   - visit slot already started when the email arrived (m15) -> urgent, person;
   - the customer's "tomorrow" is checked against the record, using the **email's** date;
   - a second email about the same ticket (m07, m22) -> person, because the first answer evidently didn't settle it;
   - otherwise a draft built from the ticket row only. Dates are absolute and the draft says "as per our records (updated 11 Dec, 7:00 am)".
5. **`SR-4011` (m14)** is *not* matched to a real ticket. It is one digit from SR-40112 and others; guessing would tell a stranger about someone else's visit. The draft asks for the full number.

Drafts never promise an ETA or a callback. Hinglish emails get a Hinglish draft (m24).
ID and phone numbers are masked in every output.

## What I did, in order

1. Read the data by hand first and listed what's odd in it (the traps are listed above and in the note) before writing code.
2. Chose rules over a model for the *decision*, so it runs with no key and every outcome has a stated reason.
3. Wrote the triage, ran it, checked all 24 outcomes against my own reading.
4. Wrote tests. **Then broke each of the four risk rules on purpose to see if a test failed.** The first version didn't: m11 landed in "person" by falling through, not because the safety rule fired, so the test passed for the wrong reason. The tests now check the category and flag, and each mutation is caught.

## Honest limits

- **The rules are keyword matches written while looking at 24 emails.** They will miss phrasings I haven't seen (for example "sparking" is covered, "the wire is hot" is not). This is the one thing I'd change first: use a model to classify and flag risk, keep these rules as a floor underneath it, and measure both on a week of real mail.
- The ticket export is a 07:00 snapshot; every email arrived after it. In production this must be a live lookup.
- Nothing here connects to a mailbox or sends anything. It is the decision layer only.
- The inbox has no sender field, so I can't check the sender owns the ticket or link threads by customer; "same ticket" stands in for "same customer".
- 9 of 24 is one small sample, not a forecast.
