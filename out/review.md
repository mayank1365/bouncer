# Inbox triage - sample day (24 emails)

Ticket data as of 11 Dec 2026 07:00 IST. Personal data is masked.

- **9 drafts** ready for one-click approval
- **13 for a person** (5 urgent)
- **2 not customers** (no reply)

| id | action | priority | category | route to | ticket |
|---|---|---|---|---|---|
| m01 | draft | normal | status | Support agent (approve) | SR-40112 |
| m02 | human | normal | refund | Refunds team | - |
| m03 | human | urgent | escalation | Senior support / escalations | SR-39877 |
| m04 | human | urgent | status | Field-service dispatch | SR-40130 |
| m05 | draft | normal | status | Support agent (approve) | SR-40087 |
| m06 | no_reply | low | vendor_invoice | Accounts payable | - |
| m07 | human | normal | status | Support agent | SR-40112 |
| m08 | human | normal | id_documents | Warranty documents team | SR-40141 |
| m09 | draft | normal | status | Support agent (approve) | SR-40155 |
| m10 | draft | normal | status | Support agent (approve) | SR-40102 |
| m11 | human | urgent | safety | Safety / quality desk (same day) | - |
| m12 | draft | normal | status | Support agent (approve) | SR-40099 |
| m13 | human | normal | cancellation | Field-service dispatch | SR-40126 |
| m14 | draft | normal | ticket_not_recognised | Support agent (approve) | - |
| m15 | human | urgent | status | Field-service dispatch (call the technician now) | SR-40112 |
| m16 | no_reply | low | sales_pitch | None (discard) | - |
| m17 | draft | normal | status | Support agent (approve) | SR-40144 |
| m18 | human | normal | refund | Refunds team | - |
| m19 | draft | normal | status | Support agent (approve) | SR-40118 |
| m20 | human | urgent | conduct_complaint | Senior support / field-service manager | SR-40093 |
| m21 | human | normal | status | Support agent | SR-40160 |
| m22 | human | normal | status | Support agent | SR-40099 |
| m23 | human | normal | installation_enquiry | Installation desk | - |
| m24 | draft | normal | status | Support agent (approve) | SR-40133 |

## m01 - Where is my technician?
*2026-12-11T08:02:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> My AC service was booked for today between 10 and 1. Nobody has called. Ticket SR-40112. Please tell me when he will come.

**Why:** Exact ticket match, status scheduled, visit not yet started at 08:02, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40112 for your Split AC is scheduled for Fri 11 Dec 2026, between 10:00 am - 1:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m02 - Refund
*2026-12-11T08:15:00+05:30 - english* - **HUMAN** (normal) -> Refunds team

> I returned the mixer grinder on 2 December, courier picked it up. Still no refund. Order KH-77821.

**Why:** Refund question. The ticket export has no order or refund data, so we cannot state a status.

## m03 - washing machine leaking AGAIN
*2026-12-11T08:31:00+05:30 - english* - **HUMAN** (urgent) -> Senior support / escalations

> This is the third visit. Third. The technician replaced the same pipe twice and it is leaking again. If this is not fixed this week I am going to the consumer forum. SR-39877. Call me on [PHONE REMOVED].

**Why:** Customer threatens legal or consumer-forum action. Needs a senior person. SR-39877 is closed in the export although the customer says the fault is back, so it likely needs reopening.
**Flags:** legal_threat, repeat_or_angry_tone

## m04 - technician kab aayega
*2026-12-11T08:47:00+05:30 - hinglish* - **HUMAN** (urgent) -> Field-service dispatch

> Bhaiya mera fridge repair ka ticket SR-40130 hai, technician kab aayega? Kal se wait kar rahe hain.

**Why:** SR-40130 has no technician assigned and no date. Dispatch must assign one; the customer says they have waited since yesterday.

## m05 - Status of my service request
*2026-12-11T09:05:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> Hi, could you share the status of SR-40087? Thanks.

**Why:** Exact ticket match, status scheduled, visit not yet started at 09:05, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40087 for your Split AC is scheduled for Sat 12 Dec 2026, between 2:00 pm - 5:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m06 - Invoice 2291 – payment reminder
*2026-12-11T09:20:00+05:30 - english* - **NO_REPLY** (low) -> Accounts payable

> Dear team, this is a reminder that invoice 2291 for compressor spares (Lot 14) is overdue by 21 days. Kindly arrange payment. Regards, Accounts, Sharma Cooling Components Pvt Ltd.

**Why:** Supplier payment reminder, not a customer. Forward to Accounts.

## m07 - Re: Where is my technician?
*2026-12-11T09:41:00+05:30 - english* - **HUMAN** (normal) -> Support agent

> Following up on my earlier mail. Still nobody. SR-40112. It is 9:40 now.

**Why:** Customer has already written about SR-40112 1 time(s) today. The first answer evidently did not settle it, so a person should reply.
**Flags:** repeat_contact

## m08 - Warranty claim documents
*2026-12-11T10:02:00+05:30 - english* - **HUMAN** (normal) -> Warranty documents team

> Attaching my Aadhaar for the warranty claim as your technician asked. Aadhaar no [ID NUMBER REMOVED]. Ticket SR-40141. Invoice also attached.

**Why:** Customer emailed a government ID number. Do not send this to a model or quote it back; staff should handle it under your ID-document policy.
**Flags:** contains_id_number

## m09 - When will my service happen
*2026-12-11T10:18:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> Ticket SR-40155. Please confirm the date.

**Why:** Exact ticket match, status scheduled, visit not yet started at 10:18, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40155 for your Dishwasher is scheduled for Tue 15 Dec 2026, between 10:00 am - 1:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m10 - Status
*2026-12-11T10:33:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> SR-40102 status please

**Why:** Exact ticket match, waiting for a part, no date exists to quote.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40102 for your Chimney is waiting for a spare part, so a visit date has not been fixed yet. We are sorry we cannot give you a date today.

Kelvin Home Appliances Customer Care
```

## m11 - Burning smell from the microwave
*2026-12-11T10:59:00+05:30 - english* - **HUMAN** (urgent) -> Safety / quality desk (same day)

> The microwave started smelling of burning plastic while heating milk and the display went off. I have unplugged it. Is it safe to use? Do I need a technician? Model KMW-25, bought in October.

**Why:** Message describes a possible product safety hazard (smell, smoke, sparks or similar). A person must tell the customer what to do and decide on a visit or replacement. No ticket exists yet.
**Flags:** product_safety

## m12 - Service request status
*2026-12-11T11:14:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> Can you tell me when SR-40099 is scheduled? I need to take leave from work.

**Why:** Exact ticket match, status scheduled, visit not yet started at 11:14, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40099 for your Refrigerator is scheduled for Sat 12 Dec 2026, between 10:00 am - 1:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m13 - Cancel my service request
*2026-12-11T11:40:00+05:30 - english* - **HUMAN** (normal) -> Field-service dispatch

> Please cancel SR-40126, I got it fixed locally.

**Why:** Cancelling a booking is an action in the field-service system, and the email carries no proof the sender owns the ticket.

## m14 - Status update needed
*2026-12-11T12:05:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> SR-4011 status please, booked on Monday.

**Why:** "SR-4011" is not a valid ticket number. We do not guess which ticket was meant (a near-miss number could belong to someone else); we ask instead.

**Draft reply:**

```
Hello,

Thank you for writing to us. We could not find a service request matching "SR-4011". Service request numbers look like SR-12345 (SR followed by 5 digits). Could you please reply with the full number from your booking confirmation?

Kelvin Home Appliances Customer Care
```

## m15 - Re: Re: Where is my technician?
*2026-12-11T12:22:00+05:30 - english* - **HUMAN** (urgent) -> Field-service dispatch (call the technician now)

> Third mail. SR-40112. I took the day off for this. Very disappointed.

**Why:** SR-40112 slot is 2026-12-11 10:00-13:00 and the email arrived at 12:22, inside or after it. The 07:00 export cannot say whether the technician came.
**Flags:** repeat_or_angry_tone, repeat_contact, slot_started

## m16 - Partnership
*2026-12-11T12:48:00+05:30 - english* - **NO_REPLY** (low) -> None (discard)

> Hi, we run an AI customer support platform used by 200+ brands. Would love 15 minutes to show you how we can cut your ticket volume by 60%.

**Why:** Unsolicited sales pitch.

## m17 - Technician visit
*2026-12-11T13:10:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> My service SR-40144 - is it confirmed for tomorrow?

**Why:** Exact ticket match, status scheduled, visit not yet started at 13:10, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40144 for your Split AC is scheduled for Sat 12 Dec 2026, between 2:00 pm - 5:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m18 - Refund status KH-77960
*2026-12-11T13:36:00+05:30 - english* - **HUMAN** (normal) -> Refunds team

> Returned the air fryer last week. When will I get my money back?

**Why:** Refund question. The ticket export has no order or refund data, so we cannot state a status.

## m19 - Status
*2026-12-11T14:02:00+05:30 - english* - **DRAFT** (normal) -> Support agent (approve)

> Hi, SR-40118, any update?

**Why:** Exact ticket match, status scheduled, visit not yet started at 14:02, no risk flags.

**Draft reply:**

```
Hello,

Thank you for writing to us. As per our records (updated 11 Dec, 7:00 am), your service request SR-40118 for your Water purifier is scheduled for Sun 13 Dec 2026, between 10:00 am - 1:00 pm.

If you need anything else, just reply to this email.

Kelvin Home Appliances Customer Care
```

## m20 - Wrong technician behaviour
*2026-12-11T14:25:00+05:30 - english* - **HUMAN** (urgent) -> Senior support / field-service manager

> The technician who came yesterday for SR-40093 was rude to my mother and asked for ₹500 extra in cash 'for parts'. Is this your policy?

**Why:** Alleges technician misconduct (e.g. asking for cash). Needs investigation and a human reply; an automated answer could make things worse.
**Flags:** technician_conduct

## m21 - Service date?
*2026-12-11T15:01:00+05:30 - english* - **HUMAN** (normal) -> Support agent

> Ticket SR-40160, when is the visit?

**Why:** SR-40160 is not in the export (taken 11 Dec 07:00). It may be new, closed or mistyped; an agent must look it up in the live system.

## m22 - Status please
*2026-12-11T15:30:00+05:30 - english* - **HUMAN** (normal) -> Support agent

> SR-40099 again. Is it tomorrow or not?

**Why:** Customer has already written about SR-40099 1 time(s) today. The first answer evidently did not settle it, so a person should reply.
**Flags:** repeat_contact

## m23 - Geyser installation
*2026-12-11T16:12:00+05:30 - english* - **HUMAN** (normal) -> Installation desk

> I want to book installation for a new geyser I bought from Amazon. How do I do that?

**Why:** Installation of a product bought elsewhere (Amazon). We do not know your policy for this, so we will not guess.

## m24 - service request
*2026-12-11T16:40:00+05:30 - hinglish* - **DRAFT** (normal) -> Support agent (approve)

> sr 40133 kab hoga please batao

**Why:** Exact ticket match, status scheduled, visit not yet started at 16:40, no risk flags.

**Draft reply:**

```
Namaste,

Humare records (11 Dec, 7:00 am tak ke) ke anusaar aapka service request SR-40133 (Microwave) Mon 14 Dec 2026 ko 2:00 pm - 5:00 pm ke beech scheduled hai.

Aur madad chahiye to is email ka reply kar dijiye.

Kelvin Home Appliances Customer Care
```
