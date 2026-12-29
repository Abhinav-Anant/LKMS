# School expense book: design

## Intent
The school records what it spends, next to the fees it collects, so the owner can see money in, money out and
the difference for any dates, with the bill kept beside each entry.

## Approaches
1. **Expenses beside fee collection (built).** One entry per expense; fee money is read from the existing payments.
   Least daily work. Does not track cash in hand.
2. **Full cash and bank book.** Adds opening balances, bank deposits and other income, so cash can be tallied daily.
   More to enter, and wrong balances if anything is missed.
3. **Expenses with principal approval.** Like 1, but an entry counts only after approval. Safer, slower.

The owner was asked; 1 is built while waiting, and 2 and 3 can be added on top of it.

## Rules
- An entry has a date (not in the future), category, amount, mode, who was paid, what for, an optional reference
  (required for cheque and bank transfer) and an optional bill (JPG, PNG or PDF, stored privately).
- Voucher numbers run per financial year (April to March): `EXP-2026-27-00001`.
- Nothing is edited or deleted. A wrong entry is cancelled with a reason and entered again.
- Admin, principal and accountant see and record; only admin and principal cancel. Office and teachers see nothing,
  because salaries are in the book.
- Categories are added, renamed or retired in the app. A starter list comes with the install.
- "Fees received" counts completed fee payments by the date paid.

## Not included
Budgets, vendor accounts, payroll calculation, other income and tax reports.
