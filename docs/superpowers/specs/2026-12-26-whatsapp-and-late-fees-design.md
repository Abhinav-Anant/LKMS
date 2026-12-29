# Late fees, fee reminders and parent messaging

## Intent
Parents get a WhatsApp message about a due or late fee, staff can write to one child's parent from the
student page, and a portal page writes to the parents of chosen classes or the whole school. Every message
names the child ("your ward Mr. Aarav Sharma").

Not in scope: the official WhatsApp Business API, replies from parents, media attachments.

## Approaches
1. **Extend the existing send queue (chosen).** New templates and endpoints on top of `messaging.outbox`,
   which already handles opt-outs, quiet hours, pacing, retries and the send log. Least new code.
2. Separate "campaign" tables with per-campaign progress, pause and cancel. Better for very large or
   scheduled sends, but more to build and maintain than one school needs.
3. Official WhatsApp Business API. No ban risk, but needs Meta verification, approved templates and a
   per-message charge. A later change of `messaging/whatsapp.py`.

## Decisions
- Late fee: kind (off, once, per day, per month), amount, grace days, optional cap, set in School settings.
  Off by default because the school's rule is not known. Added by the daily reminder job; it only grows.
  A principal or admin can waive it. A pending UPI report pauses it. Back-dated office payments are
  charged the late fee of the day the money was paid.
- RTE children (`Student.is_rte`, added by the student-records work) get no late fee and no fee reminder.
- Titles: "Mr." for boys, "Miss" for girls, none otherwise.
- A custom message starts with "Dear Parent, regarding your ward ...:" unless the text uses `{ward}`.
  `{first_name}` and `{class}` are also filled in.
- One message per child, so siblings' parents get one for each.
- Class and school messages: admin and principal. One student: also office staff.
- Broadcasts wait behind sign-in codes, receipts and absence alerts in the queue.
