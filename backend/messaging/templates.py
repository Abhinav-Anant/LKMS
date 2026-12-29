"""The words of every WhatsApp message LKMS sends. Edit here to change the wording.

Each builder takes the `notify()` context and returns a list of (phone, text, student)
to send, or [] when the event needs no message.
"""

from django.conf import settings

from core.models import SchoolProfile


def _school():
    return SchoolProfile.get().name


def _money(value):
    text = f"₹{value:,.2f}"
    return text[:-3] if text.endswith(".00") else text


def _date(value):
    return f"{value:%d %b %Y}"


FOOTER = "\n\nTo stop these messages, tell the school office."


def student_phone(student):
    """The number to message about a student: the primary contact, else any guardian."""
    link = student.guardian_links.select_related("guardian").order_by("-is_primary_contact", "id").first()
    return link.guardian.phone if link else ""


def _about(student, text):
    phone = student_phone(student)
    return [(phone, f"{_school()}: {text}{FOOTER}", student)] if phone else []


def ward_name(student):
    """The child as parents are told about them: "Mr. Aarav Sharma", "Miss Riya Verma"."""
    title = {"M": "Mr. ", "F": "Miss "}.get(student.gender, "")
    return f"{title}{student.full_name}"


def custom_message(ctx):
    """A message written by staff. It opens with the child's name unless the text already uses {ward}."""
    s, body = ctx["student"], ctx["body"]
    if "{ward}" not in body:
        body = "Dear Parent, regarding your ward {ward}:\n\n" + body
    enrollment = s.current_enrollment() if "{class}" in body else None
    section = f"{enrollment.section.school_class.name} {enrollment.section.name}" if enrollment else ""
    for key, value in (("{first_name}", s.first_name), ("{class}", section), ("{ward}", ward_name(s))):
        body = body.replace(key, value)
    return _about(s, body)


def parent_login_code(ctx):
    return [(ctx["phone"], f"{_school()}: your parent portal sign-in code is {ctx['code']}. "
             f"It works for {ctx['minutes']} minutes. Do not share it with anyone.", None)]


def fee_reminder(ctx):
    s = ctx["student"]
    when = (f"was due on {_date(ctx['due_date'])} and is overdue" if ctx["overdue"] else f"is due on {_date(ctx['due_date'])}")
    late_fee = f" This includes a late fee of {_money(ctx['late_fee'])}." if ctx.get("late_fee") else ""
    return _about(s, f"Dear Parent, your ward {ward_name(s)}'s fee of {_money(ctx['balance'])} (bill {ctx['invoice']}) "
                     f"{when}.{late_fee} Pay by UPI here: {ctx['pay_link']} or at the school office.")


def fee_payment_received(ctx):
    s = ctx["student"]
    return _about(s, f"we received {_money(ctx['amount'])} for {s.full_name}. Receipt number {ctx['receipt']}. Thank you.")


def fee_upi_submitted(ctx):
    s = ctx["student"]
    return _about(s, f"we got your UPI payment details for {s.full_name} ({_money(ctx['amount'])}, UTR {ctx['utr']}). "
                     "The school will check them and send the receipt.")


def fee_upi_rejected(ctx):
    s = ctx["student"]
    return _about(s, f"we could not match your UPI payment for {s.full_name} (bill {ctx['invoice']}): {ctx['reason']}. "
                     "Please contact the school office.")


def _track_link():
    return f"{settings.FRONTEND_BASE_URL}/track"


def admission_submitted(ctx):
    a = ctx["application"]
    if not a.primary_phone:
        return []
    return [(a.primary_phone, f"{_school()}: application {a.application_number} for {a.child_name} has been received. "
             f"Track it at {_track_link()}{FOOTER}", None)]


def admission_status_changed(ctx):
    a = ctx["application"]
    if not a.primary_phone:
        return []
    message = f" {a.status_message}" if a.status_message else ""
    return [(a.primary_phone, f"{_school()}: application {a.application_number} for {a.child_name} is now "
             f"'{a.get_status_display()}'.{message} Track it at {_track_link()}{FOOTER}", None)]


def attendance_absent(ctx):
    from .models import OutgoingMessage

    s = ctx["student"]
    # Marked absent, corrected, then absent again: tell the parent only once a day.
    if OutgoingMessage.objects.filter(event="attendance.absent", student=s, created_at__date=ctx["date"]).exists():
        return []
    return _about(s, f"{s.full_name} was marked absent today ({_date(ctx['date'])}). "
                     "If you did not expect this, please contact the class teacher.")


def notice_published(ctx):
    notice = ctx["notice"]
    body = notice.body if len(notice.body) <= 900 else notice.body[:900].rsplit(" ", 1)[0] + "…"
    return [(phone, f"{_school()}: {notice.title}\n\n{body}{FOOTER}", None) for phone in ctx["phones"]]


def homework_posted(ctx):
    post = ctx["homework"]
    body = post.body if len(post.body) <= 700 else post.body[:700].rsplit(" ", 1)[0] + "…"
    heading = f"{post.subject.name} {post.kind}" if post.subject else post.get_kind_display().lower()
    due = f"\nDue: {_date(post.due_date)}" if post.due_date else ""
    enrollments = post.section.enrollments.filter(status__in=post.section.enrollments.model.IN_CLASS).select_related("student")
    messages = []
    for e in enrollments:
        messages += _about(e.student, f"{heading} for {e.student.full_name} ({_date(post.date)})\n\n"
                                      f"{post.title}" + (f"\n{body}" if body else "") + due)
    return messages


def leave_decided(ctx):
    leave = ctx["leave"]
    s = leave.student
    days = _date(leave.start_date)
    if leave.end_date != leave.start_date:
        days += f" to {_date(leave.end_date)}"
    outcome = "approved" if leave.status == "approved" else "not approved"
    note = f" {leave.decision_note}" if leave.decision_note else ""
    text = f"leave for {s.full_name} on {days} is {outcome}.{note}"
    phone = leave.requested_by.phone if leave.requested_by and leave.requested_by.phone else student_phone(s)
    return [(phone, f"{_school()}: {text}{FOOTER}", s)] if phone else []


def report_card_published(ctx):
    from .models import OutgoingMessage

    s, term = ctx["student"], ctx["term"]
    label = f"{term.name} {term.session.name}"
    # Published, withdrawn for a correction, then published again: one message is enough.
    if OutgoingMessage.objects.filter(event="report_card.published", student=s, text__contains=label).exists():
        return []
    return _about(s, f"the {label} report card of {s.full_name} is ready. "
                     f"See it in the parent portal: {settings.FRONTEND_BASE_URL}/parent")


def tc_issued(ctx):
    tc = ctx["tc"]
    return _about(tc.student, f"transfer certificate {tc.number} for {tc.student.full_name} has been issued. "
                              "Please collect it from the school office.")


BUILDERS = {
    "parent_login_code": parent_login_code,
    "fee.reminder": fee_reminder,
    "fee.payment_received": fee_payment_received,
    "fee.upi_submitted": fee_upi_submitted,
    "fee.upi_rejected": fee_upi_rejected,
    "admission.submitted": admission_submitted,
    "admission.status_changed": admission_status_changed,
    "attendance.absent": attendance_absent,
    "notice.published": notice_published,
    "homework.posted": homework_posted,
    "leave.decided": leave_decided,
    "report_card.published": report_card_published,
    "tc.issued": tc_issued,
    "message.custom": custom_message,
    "message.broadcast": custom_message,
}

LOGIN_EVENTS = {"parent_login_code"}
