"""Leave a parent asks for on behalf of a child, decided by the class teacher or principal."""

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from academics.models import Enrollment
from academics.scope import can_take_attendance, sees_all
from core import audit
from core.notify import notify
from core.permissions import has_capability
from schoolcalendar.services import working_days

from .models import AttendanceRecord, LeaveRequest

# A parent may report a sick child after the fact, up to this many days back.
BACKDATE_DAYS = 7
MAX_DAYS = 30
S = LeaveRequest.Status


def enrollment_of(leave):
    return (
        Enrollment.objects.filter(student=leave.student_id, session__is_current=True, status=Enrollment.Status.ACTIVE)
        .select_related("section__school_class", "section__session")
        .first()
    )


@transaction.atomic
def request_leave(request, child, start, end, reason):
    today = timezone.localdate()
    enrollment = child.current_enrollment()
    if enrollment is None:
        raise ValidationError({"start_date": "Your child is not in a class at the moment. Please contact the school."})
    session = enrollment.section.session
    if end < start:
        raise ValidationError({"end_date": "The last day cannot be before the first day."})
    if (today - start).days > BACKDATE_DAYS:
        raise ValidationError({"start_date": f"Leave can be reported at most {BACKDATE_DAYS} days late."})
    if (end - start).days >= MAX_DAYS:
        raise ValidationError({"end_date": f"Ask for at most {MAX_DAYS} days at a time."})
    if not (session.start_date <= start and end <= session.end_date):
        raise ValidationError({"start_date": "These dates are outside the current school session."})
    if not working_days(start, end):
        raise ValidationError({"start_date": "The school is closed on all of these dates."})
    # Lock the child's row so two quick taps cannot create two requests for the same days.
    type(child).objects.select_for_update().get(pk=child.pk)
    if LeaveRequest.objects.filter(student=child, status__in=[S.PENDING, S.APPROVED],
                                   start_date__lte=end, end_date__gte=start).exists():
        raise ValidationError({"start_date": "There is already a leave request for some of these days."})
    leave = LeaveRequest.objects.create(student=child, start_date=start, end_date=end, reason=reason,
                                        requested_by=request.user)
    audit.record(request, "leave.requested", leave)
    return leave


@transaction.atomic
def cancel(request, leave):
    leave = LeaveRequest.objects.select_for_update().get(pk=leave.pk)
    upcoming = leave.status == S.APPROVED and leave.start_date > timezone.localdate()
    if leave.status != S.PENDING and not upcoming:
        raise ValidationError({"status": "This request can no longer be cancelled."})
    leave.status = S.CANCELLED
    leave.save(update_fields=["status"])
    audit.record(request, "leave.cancelled", leave)
    return leave


def visible_to(user):
    """Requests of current students that this staff member may see."""
    # One filter() call, so every condition applies to the same (current) enrollment.
    current = {"student__enrollments__session__is_current": True,
               "student__enrollments__status": Enrollment.Status.ACTIVE}
    if not (sees_all(user) or user.role == "office"):
        current["student__enrollments__section__class_teacher"] = user
    return LeaveRequest.objects.filter(**current).select_related("student", "requested_by", "decided_by")


def can_decide(user, enrollment):
    return bool(enrollment) and has_capability(user, "attendance.mark") and can_take_attendance(user, enrollment.section)


@transaction.atomic
def decide(request, leave, decision, note=""):
    leave = LeaveRequest.objects.select_for_update().get(pk=leave.pk)
    if not can_decide(request.user, enrollment_of(leave)):
        raise PermissionDenied("Only the class teacher or principal can decide this request.")
    if leave.status != S.PENDING:
        raise ValidationError({"status": f"This request is already {leave.get_status_display().lower()}."})
    leave.status, leave.decision_note = decision, note
    leave.decided_by, leave.decided_at = request.user, timezone.now()
    leave.save(update_fields=["status", "decision_note", "decided_by", "decided_at"])
    if decision == S.APPROVED:
        # Days already marked absent become leave; days not yet marked are pre-filled on the register.
        AttendanceRecord.objects.filter(
            student=leave.student_id, date__range=(leave.start_date, leave.end_date),
            status=AttendanceRecord.Status.ABSENT,
        ).update(status=AttendanceRecord.Status.LEAVE, updated_at=timezone.now())
    audit.record(request, f"leave.{decision}", leave)
    notify("leave.decided", leave=leave)
    return leave


def students_on_leave(day, student_ids=None):
    """Ids of students with approved leave covering `day`."""
    q = Q(status=S.APPROVED, start_date__lte=day, end_date__gte=day)
    if student_ids is not None:
        q &= Q(student_id__in=student_ids)
    return set(LeaveRequest.objects.filter(q).values_list("student_id", flat=True))
