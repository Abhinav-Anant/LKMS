from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from academics.models import AcademicSession, TimetableEntry
from core import audit
from core.permissions import has_capability
from schoolcalendar.services import is_working_day, working_days

from .models import LeaveRequest, LeaveType, StaffAttendance, StaffMember, Substitution

Status = StaffAttendance.Status
# Roles that stand in front of a class.
TEACHING_ROLES = {"teacher", "principal", "admin"}


def check_register_date(day):
    if day > timezone.localdate():
        raise ValidationError({"date": "Attendance cannot be marked for a future date."})
    if not is_working_day(day, staff=True):
        raise ValidationError({"date": "This is not a school day."})


def approved_leave(day):
    """{staff_id: approved request} covering `day`."""
    if not is_working_day(day, staff=True):
        return {}
    qs = LeaveRequest.objects.filter(status=LeaveRequest.Status.APPROVED, start_date__lte=day, end_date__gte=day)
    return {r.staff_id: r for r in qs.select_related("leave_type")}


def leave_status(request):
    return Status.HALF_DAY if request.half_day else Status.LEAVE


def away_on(day):
    """{staff_id: status} of those not fully in school. The marked register wins over an approved leave."""
    away = {staff_id: leave_status(r) for staff_id, r in approved_leave(day).items()}
    for staff_id, status in StaffAttendance.objects.filter(date=day).values_list("staff_id", "status"):
        if status in StaffAttendance.AWAY:
            away[staff_id] = status
        else:
            away.pop(staff_id, None)
    return away


@transaction.atomic
def mark(request, day, rows):
    check_register_date(day)
    allowed = {m.pk for m in StaffMember.current()}
    unknown = [r["staff"] for r in rows if r["staff"] not in allowed]
    if unknown:
        raise ValidationError({"records": f"These people are not on the staff register: {unknown}"})
    for row in rows:
        StaffAttendance.objects.update_or_create(
            staff_id=row["staff"], date=day,
            defaults={"status": row["status"], "note": row.get("note", ""), "marked_by": request.user},
        )
    audit.record(request, "staff_attendance.marked", request.user, date=day.isoformat(), rows=len(rows))
    drop_stale_cover(day)


def drop_stale_cover(day):
    """Remove cover that no longer makes sense: the absent teacher is in after all, or the substitute is now away."""
    away = away_on(day)
    cover = Substitution.objects.filter(date=day)
    cover.exclude(absent_id__in=away).delete()
    cover.filter(substitute_id__in=[s for s, status in away.items() if status != Status.HALF_DAY]).delete()


def drop_stale_cover_between(start, end):
    for day in set(Substitution.objects.filter(date__range=(start, end)).values_list("date", flat=True)):
        drop_stale_cover(day)


# ── Leave ────────────────────────────────────────────────────────────────

def session_for(day):
    return AcademicSession.objects.filter(start_date__lte=day, end_date__gte=day).order_by("-is_current").first()


def balances(member, session):
    totals = {}
    if session:
        qs = LeaveRequest.objects.filter(staff=member, start_date__range=(session.start_date, session.end_date))
        for row in qs.filter(status__in=LeaveRequest.OPEN).values("leave_type", "status").annotate(total=Sum("days")):
            totals[row["leave_type"], row["status"]] = row["total"]
    result = []
    for kind in LeaveType.objects.all():
        used = totals.get((kind.pk, "approved"), Decimal(0))
        pending = totals.get((kind.pk, "pending"), Decimal(0))
        if not kind.is_active and not (used or pending):
            continue
        result.append({
            "leave_type": kind.pk, "name": kind.name, "allowed": kind.days_per_year, "used": used, "pending": pending,
            "remaining": None if kind.days_per_year is None else kind.days_per_year - used,
        })
    return result


@transaction.atomic
def apply_for_leave(request, member, leave_type, start_date, end_date, half_day, reason):
    StaffMember.objects.select_for_update().get(pk=member.pk)  # one application at a time per person
    if end_date < start_date:
        raise ValidationError({"end_date": "The last day cannot be before the first day."})
    session = session_for(start_date)
    if not session or end_date > session.end_date:
        raise ValidationError({"start_date": "Choose dates inside one school session."})
    if half_day and start_date != end_date:
        raise ValidationError({"half_day": "A half day must start and end on the same date."})
    days = working_days(start_date, end_date, staff=True)
    if not days:
        raise ValidationError({"start_date": "There is no school day in these dates."})
    if LeaveRequest.objects.filter(
        staff=member, status__in=LeaveRequest.OPEN, start_date__lte=end_date, end_date__gte=start_date
    ).exists():
        raise ValidationError({"start_date": "Leave is already requested for some of these dates."})
    leave = LeaveRequest.objects.create(
        staff=member, leave_type=leave_type, start_date=start_date, end_date=end_date, half_day=half_day,
        days=Decimal("0.5") if half_day else len(days), reason=reason,
    )
    audit.record(request, "leave.requested", leave, days=str(leave.days))
    return leave


def locked_leave(pk):
    return LeaveRequest.objects.select_for_update().get(pk=pk)


@transaction.atomic
def decide(request, leave, approve, note):
    leave = locked_leave(leave.pk)
    if leave.status != LeaveRequest.Status.PENDING:
        raise ValidationError({"status": "This request has already been decided or cancelled."})
    own = leave.staff.user_id == request.user.pk
    if own and not (request.user.is_superuser or request.user.role == "admin"):
        raise PermissionDenied("Someone else has to decide your own leave.")
    leave.status = LeaveRequest.Status.APPROVED if approve else LeaveRequest.Status.REJECTED
    leave.decided_by, leave.decided_at, leave.decision_note = request.user, timezone.now(), note
    leave.save()
    if approve:
        # Days already marked absent turn into leave.
        StaffAttendance.objects.filter(
            staff=leave.staff, date__range=(leave.start_date, leave.end_date), status=Status.ABSENT
        ).update(status=leave_status(leave), updated_at=timezone.now())
        drop_stale_cover_between(leave.start_date, leave.end_date)
    audit.record(request, f"leave.{leave.status}", leave)
    return leave


@transaction.atomic
def cancel(request, leave):
    leave = locked_leave(leave.pk)
    if leave.status not in LeaveRequest.OPEN:
        raise ValidationError({"status": "This request cannot be cancelled."})
    approver = has_capability(request.user, "leave.approve")
    if leave.status == LeaveRequest.Status.APPROVED and not approver and leave.start_date <= timezone.localdate():
        raise PermissionDenied("Ask the principal to cancel leave that has already started.")
    leave.status = LeaveRequest.Status.CANCELLED
    leave.save(update_fields=["status"])
    # The register keeps what happened on past days; days still to come are no longer leave.
    StaffAttendance.objects.filter(
        staff=leave.staff, date__range=(max(leave.start_date, timezone.localdate()), leave.end_date),
        status__in=[Status.LEAVE, Status.HALF_DAY],
    ).delete()
    drop_stale_cover_between(leave.start_date, leave.end_date)
    audit.record(request, "leave.cancelled", leave)
    return leave


# ── Substitutes ──────────────────────────────────────────────────────────

def entries_on(day):
    """The current session's timetable for that weekday. No classes on a students' holiday."""
    if not is_working_day(day):
        return TimetableEntry.objects.none()
    return TimetableEntry.objects.filter(
        section__session=AcademicSession.current(), weekday=day.isoweekday()
    ).select_related("section__school_class", "period", "subject", "teacher")


def substitution_board(day):
    """One row per period of an absent teacher, with who is free to take it."""
    members = StaffMember.current()
    by_user = {m.user_id: m for m in members if m.user_id}
    away = away_on(day)
    entries = list(entries_on(day).order_by("period__number", "section__school_class__order", "section__name"))
    cover = {(s.section_id, s.period_id): s for s in Substitution.objects.filter(date=day)}
    teaching = {(e.teacher_id, e.period_id) for e in entries if e.teacher_id}
    covering = {(s.substitute_id, s.period_id) for s in cover.values()}
    candidates = [
        m for m in members
        if m.user and m.user.role in TEACHING_ROLES and away.get(m.pk) not in (Status.ABSENT, Status.LEAVE)
    ]
    rows = []
    for e in entries:
        absent = by_user.get(e.teacher_id)
        if not absent or absent.pk not in away:
            continue
        assigned = cover.get((e.section_id, e.period_id))
        free = [
            {"id": m.pk, "name": m.display_name} for m in candidates
            if m.pk != absent.pk
            and (m.user_id, e.period_id) not in teaching
            and ((m.pk, e.period_id) not in covering or (assigned and assigned.substitute_id == m.pk))
        ]
        rows.append({
            "section": e.section_id, "section_label": f"{e.section.school_class.name} {e.section.name}",
            "period": e.period_id, "period_number": e.period.number, "subject": e.subject.name,
            "absent": absent.pk, "absent_name": absent.display_name, "absent_status": away[absent.pk],
            "substitute": assigned.substitute_id if assigned else None, "free": free,
        })
    return rows


@transaction.atomic
def assign(request, day, section_id, period_id, substitute_id):
    if substitute_id is None:
        Substitution.objects.filter(date=day, section_id=section_id, period_id=period_id).delete()
        return
    row = next((r for r in substitution_board(day) if (r["section"], r["period"]) == (section_id, period_id)), None)
    if row is None:
        raise ValidationError({"period": "No absent teacher has this period on that day."})
    if substitute_id not in [f["id"] for f in row["free"]]:
        raise ValidationError({"substitute": "That teacher is not free for this period."})
    entry = entries_on(day).get(section_id=section_id, period_id=period_id)
    cover, _ = Substitution.objects.update_or_create(
        date=day, section_id=section_id, period_id=period_id,
        defaults={"subject": entry.subject, "absent_id": row["absent"], "substitute_id": substitute_id,
                  "assigned_by": request.user},
    )
    audit.record(request, "substitute.assigned", cover, date=day.isoformat())


def stands_in_for_class_teacher(user, section, day):
    """True when `user` is covering a period of this section that day because its class teacher is away."""
    if not section.class_teacher_id:
        return False
    return Substitution.objects.filter(
        date=day, section=section, substitute__user=user, absent__user_id=section.class_teacher_id
    ).exists()
