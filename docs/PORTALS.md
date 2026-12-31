# Portals: teachers, parents and the school office (Phase 3)

## Signing in

| Who | How | Where |
| --- | --- | --- |
| Staff | Username and password. New accounts and resets get a temporary password; the person must choose their own at first sign-in. | `/staff/login` |
| Parents | Mobile number and a one-time 6-digit code. | `/parent/login` (the **Parents** link on the public site) |

### Parent codes

A parent account is the guardian mobile number on the student record. Every studying child whose guardian has that
number appears under the one sign-in, so brothers and sisters show together.

There are two ways to get a code:

1. **The parent asks for one** on the sign-in page. The code is valid for 10 minutes and is sent on WhatsApp
   (see `WHATSAPP.md`). While WhatsApp is switched off it is only logged.
2. **The school office issues one** from the student's page: **Parent sign-in code** under a parent's details.
   It is valid for 24 hours, is shown once and is recorded in the audit log. The parent opens the sign-in page,
   chooses *I already have a code from the school office*, and enters it. This works today.

Safety rules: only a keyed hash of each code is stored; a new code cancels the old one; five wrong tries lock the
code; at most 3 requested codes per number per 15 minutes; the request page gives the same answer whether or not
the number is registered, so numbers cannot be checked one by one.

Parent accounts have no password and cannot use the staff sign-in or any staff page.

## Teachers

**My classes** lists the sections the teacher is class teacher of or teaches a subject in, and their week's timetable.

- **Attendance:** the class teacher marks each child Present, Absent, Late or On leave for the day
  (*Mark the rest present* fills in the rest). Teachers can correct up to 7 days back; older days and other
  classes need the principal. No future dates, no Sundays, no holidays. Subject teachers can view the register but not change it.
  *Monthly summary* shows each child's totals; late counts as present, under 75% is shown in red.
- **Tests and marks:** a subject teacher creates a test (name, date, maximum marks) for a subject they teach in that
  section and enters marks, absences and remarks. Marks stay a draft until **Show to parents**. After that only the
  principal can change or withdraw them. The class teacher can see every subject's tests for their class.
- **Notices:** teachers post to parents of their own classes.
- **Homework and diary:** from **My classes**, the class teacher posts for the whole class or any subject; a subject
  teacher posts for their own subject. Up to 5 photos or PDFs can be attached. Every post notifies parents who use
  the app. Ticking *Also send to parents on WhatsApp* also sends one message per child, once, within the usual quiet
  hours and daily limit. Old posts can be searched by words and dates.
- **Checking homework:** *Check homework* marks each child Done, Incomplete, Not done or Excused, with a comment.
  Parents are alerted in the app (not WhatsApp) for Incomplete, Not done and new comments. The list shows whose
  parents have seen the post. Parents' questions appear on **My classes** and are answered on the post. The post's
  author, the class teacher, that subject's teacher, the principal and the administrator may mark and reply. Once
  children are marked, only the principal or administrator can delete the post.
- **Homework summary** (principal, administrator, office): **Homework** shows what each class was given and which
  children often miss it.
- **Evening notification:** *School settings > Homework notifications* replaces the notification for each post with
  one at 5 PM. Posts made after 5 PM go at once. The `lkms-push-sender` service sends it.
- **Student leave:** parents' requests. The class teacher (or principal, administrator) approves or declines; the
  office can see them. Approved days are pre-filled as *On leave* on the register, days already marked absent change
  to leave, and no "absent" message goes out for them. The parent gets the answer on WhatsApp.

## School calendar

**Calendar** holds holidays and events. Office, principal and administrator add them; all staff and parents see them.
Sunday is always off and needs no entry. Attendance cannot be marked on a holiday. A holiday can be marked
*for students only*. Code that needs working days should use `schoolcalendar.services`.

## Parents

After signing in, a parent sees each child, and for each child:

- **Attendance** for any month, with the percentage.
- **Fees:** bills, what is due, a **Pay** button that opens the existing UPI QR payment page (see `FEES.md`), and
  receipts to download.
- **Marks** that teachers have shown to parents.
- **Timetable** for the child's class.
- **Homework** and class diary notes: the full history by month, subject or words, attached files, whether it was
  done, the teacher's comment, the month's total, and questions to the teacher.
- **Leave:** ask for leave (up to 30 days at a time, a sick day can be reported up to 7 days late), see the answer,
  and cancel a request that is still waiting or has not started.

**Holidays** lists the school calendar.

**Notices** shows school-wide notices for parents and notices for their children's classes.

## Principal and administrator

- **Dashboard:** students by class, today's attendance and which registers are not marked, fees billed, collected
  and outstanding, and what is waiting (admissions, UPI payments to check, concession requests).
- **School setup:** class teachers and section capacity, subject teachers per section, the timetable grid,
  bell times, subjects and academic sessions (make current, open or close admissions). A teacher cannot be put in two
  classes in the same period.
- **School setup > Promotion:** move a section into the next session at year end (see below).
- **Users:** add staff with a temporary password, change role, deactivate, reset password. Until a temporary password is
  replaced, the API refuses everything except changing it. Only an administrator can
  create or change administrator accounts. Nobody can deactivate themselves. The page also shows which role can do
  what. Changing those rules is a code change in `backend/core/permissions.py`.
- **Notices:** office staff, principal and administrator post to everyone, staff only, or parents, for the whole
  school or chosen classes.

## Year-end promotion

In **School setup**:

1. **Sessions:** add the new session if it is not there.
2. **Promotion:** press **Copy sections** to give the new session the same sections, then go through each section.
   Every child is set to move up to the section of the same name; change the ones who stay in the same class or go to
   another section, then save. The last exam term's result is shown to help decide. It never decides by itself.
3. **Sessions:** press **Make current** when the new session starts, then set class teachers, subject teachers and the
   timetable for it.

Step 2 can be done before the old session ends: its registers, marks and fees keep listing the promoted children. The
highest class can be passed out only once the session is over or the new one is current, because that ends the
parents' portal access. A child who is leaving needs a transfer certificate instead: choose **Decide later**.

**Undo** puts one child back, until attendance, marks, fee bills or concessions exist for them in the new session.
Concessions are per session and are not carried over: request them again for the new session.

## Placeholders to confirm with the school

`seed_lkms_defaults` adds 10 subjects and 6 periods (8:00 to 12:20) as placeholders. The 7-day correction window
and the 75% attendance warning are also guesses.

## API

| Area | Endpoints |
| --- | --- |
| Promotion | `GET/POST academics/promotion/`, `POST academics/promotion/undo/`, `POST academics/promotion/copy-sections/` |
| Parent sign-in | `POST /api/v1/auth/parent/request-code/`, `POST /api/v1/auth/parent/verify-code/`, `POST /api/v1/auth/parent/issue-code/` (office) |
| Staff accounts | `/api/v1/auth/users/` (+ `reset-password/`), `GET /api/v1/auth/permissions/` |
| Teaching | `/api/v1/academics/subjects/`, `teaching-assignments/`, `periods/`, `timetable/`, `my-sections/`, `my-timetable/` |
| Attendance | `GET/POST /api/v1/attendance/sheet/?section=&date=`, `GET /api/v1/attendance/month/?section=&month=` |
| Marks | `/api/v1/assessments/` (+ `marks/`, `publish/`, `unpublish/`) |
| Notices | `/api/v1/notices/` |
| Calendar, homework, leave | `/api/v1/calendar/`, `/api/v1/homework/` (+ `register/`, `reply/`, `attachments/`, `questions/`, `overview/`), `/api/v1/attendance/leave/` (+ `decide/`) |
| Parent portal | `/api/v1/parent/children/`, `children/<id>/attendance/`, `fees/`, `receipts/<payment>/`, `marks/`, `timetable/`, `homework/`, `leave/`, `/api/v1/parent/calendar/`, `/api/v1/parent/notices/` |
| Reports | `GET /api/v1/reports/dashboard/` |

## The parent app and notifications

Parents can install the portal as an app and get the school's messages as notifications, in addition to WhatsApp.

- **Android:** open `/parent` in Chrome, sign in, tap **Install app**, then **Turn notifications on**.
- **iPhone or iPad (iOS 16.4+):** open `/parent` in Safari, **Share → Add to Home Screen**, open the new icon, sign in, turn notifications on.
- The app's name, colour and icon come from School setup (name, brand colour, logo).
- Homework notifications are sent to the app for every post, whether or not it goes on WhatsApp.
- Every WhatsApp alert is copied to the parent's devices, even if they opted out of WhatsApp. Sign-in codes are not.
  Quiet hours apply. Signing out stops notifications on that device.
- Needs HTTPS and the `lkms-push-sender` service (`deploy/lkms-push-sender.service`). No keys to set up.
  The server must be able to reach the browser makers' push services over HTTPS.
