# Staff attendance, leave and substitutes

Staff sign in and open **Staff leave**. What they see depends on their role.

| Screen | Who | What it does |
|---|---|---|
| My leave | All staff | Balance for the session, apply (full or half day), cancel |
| Staff attendance | Office, principal, admin | Daily register, monthly summary, add helpers who have no login |
| Substitutes | Office, principal, admin | Periods of absent teachers and who is free to cover each |
| Leave requests | Principal, admin | Approve or refuse, and set leave types and yearly allowances |

## Rules

- The office marks the register. Staff do not mark themselves.
- Sundays and school holidays are not register or leave days. A holiday marked "students only" is a working day for staff.
- Leave types start as Casual (12 days), Sick (10) and Unpaid (no limit). Change them to the school's own rules.
- A request over the allowance is still accepted. The approver sees a warning.
- Nobody approves their own leave, except an administrator.
- An approved leave is filled into the register, and past "absent" marks in those dates become leave.
- A teacher counts as away if the register says absent, half day or on leave, or an approved leave covers the date and the
  register says nothing else. Their periods come from the timetable.
- A substitute covering an absent class teacher can take that class's student attendance for that day.
- Salary and payroll are not part of this.

## Choices made

The alternative to an office-marked register was staff marking themselves from their own logins. It was not chosen:
without a location or device check it is easy to mark from home.

The register is its own list rather than the list of logins, so that helpers without a login can be on it.

The code is in `backend/staffing` and `frontend/src/pages/staff/team`. The API is under `/api/v1/staff/`.
