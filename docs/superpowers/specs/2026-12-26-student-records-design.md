# Student records and certificates: design

Asked for by Abhinav: RTE student tracking and reimbursement records, UDISE+ export with PEN and
APAAR consent (including recorded refusals), and ID cards, bonafide certificates and a printable
admission register.

## Approaches
1. **Separate records beside `Student`** (chosen). New apps `rte` and `udise`; only one flag,
   `Student.is_rte`, on the student itself so fee code can filter on it. Little overlap with other work.
2. All new fields on `Student`. Simpler queries, but a very wide table and clashes with other work.
3. RTE as a 100% fee concession. No new fee logic, but zero-value invoices and no claim records.

## Decisions (open to correction)
- RTE children get no fee invoices. The school enters the state's per-child amount each session;
  a claim is the lower of that and the class's fee for the year. Claims are recorded by instalment.
- A child past Class 8 is flagged for the office to end the RTE seat; nothing ends by itself.
- UDISE+ has no upload interface, so the export is an Excel sheet in the order of the
  Data Capture Format 2025-26 (section 4), with a second sheet listing what is missing.
  It holds full Aadhaar numbers, so only admin and principal can download it.
- APAAR consent and refusal are kept as a history. An APAAR ID can be saved and exported only while
  consent stands. Refusal changes nothing else.
- Bonafide certificates are numbered per session and frozen as printed. ID cards print 9 to an A4 page.

## Sources
- UDISE+ DCF 2025-26 (mirror of the Ministry document):
  https://educationforallinindia.com/wp-content/uploads/2025/07/UDISE-DCF-2025-26-Ministry-of-Education.pdf
- APAAR consent/refusal form (mirror):
  https://educationforallinindia.com/wp-content/uploads/2026/04/new-revised-APAAR-ID-parents-consent-form-ministry-of-education.pdf
- Supreme Court on the refusal option (July 2026):
  https://www.scconline.com/blog/post/2026/07/27/sc-directs-opt-out-option-in-apaar-consent-form/
- RTE reimbursement rule of thumb (secondary source, confirm on rajpsp):
  https://chalkbell.com/blog/rte-reimbursement-rajasthan-records/
