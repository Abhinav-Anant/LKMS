"""Year-end promotion: moving the students of a section into the next session.

It can be done before the old session ends. The old enrollment is marked promoted or detained, and a new one is
made in the new session; the old session's registers, marks and fees keep working (Enrollment.IN_CLASS).
"""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from assessments.models import Mark
from attendance.models import AttendanceRecord
from core import audit
from exams import report
from exams.models import ExamTerm
from fees.models import Concession, Invoice
from students.models import Student

from .models import Enrollment, Section

E = Enrollment.Status
PROMOTE, DETAIN, PASS_OUT = "promote", "detain", "pass_out"
OLD_STATUS = {PROMOTE: E.PROMOTED, DETAIN: E.DETAINED, PASS_OUT: E.COMPLETED}


def check_sessions(from_session, to_session):
    if to_session.start_date <= from_session.start_date:
        raise ValidationError({"to_session": f"Choose a session later than {from_session.name}."})


def pass_out_problem(section):
    """Why students of this section cannot be passed out yet, or "" when they can."""
    if section.school_class.next_class() is not None:
        return "Only students of the highest class can be passed out."
    if section.session.is_current and section.session.end_date >= timezone.localdate():
        return ("Passing out ends the parent's portal access, so it can be done once the session is over "
                "or a new session is made current.")
    return ""


def _results(section):
    """Each student's result in the last exam term of the session that has marks, to help the decision."""
    for term in ExamTerm.objects.filter(session=section.session).order_by("-order"):
        if report.term_assessments(term, section):
            return term, {c["student"].pk: c for c in report.build(term, section)}
    return None, {}


def overview(section, to_session):
    """Everything the promotion screen shows for one section."""
    check_sessions(section.session, to_session)
    next_class = section.school_class.next_class()
    placed = {
        e.student_id: e for e in Enrollment.objects.filter(session=to_session, student__enrollments__section=section)
        .select_related("section__school_class")
    }
    term, cards = _results(section)
    students = []
    for e in (Enrollment.objects.filter(section=section, status__in=Enrollment.IN_CLASS)
              .select_related("student").order_by("roll_number", "student__first_name")):
        new, card = placed.get(e.student_id), cards.get(e.student_id)
        students.append({
            "student": e.student_id, "name": e.student.full_name, "admission_number": e.student.admission_number,
            "roll_number": e.roll_number, "status": e.status, "status_label": e.get_status_display(),
            "new_section": f"{new.section.school_class.name} {new.section.name}" if new else "",
            "new_roll_number": new.roll_number if new else None,
            "can_move": new is None and e.status == E.ACTIVE and e.student.status == Student.Status.ACTIVE,
            "percent": card["percent"] if card else None, "result": card["result"] if card else "",
        })

    def sections(school_class):
        rows = Section.objects.filter(session=to_session, school_class=school_class).order_by("name")
        return [{
            "id": s.pk, "label": f"{school_class.name} {s.name}", "name": s.name, "capacity": s.capacity,
            "strength": s.enrollments.filter(status__in=Enrollment.IN_CLASS).count(),
        } for s in rows]

    return {
        "section_label": f"{section.school_class.name} {section.name}",
        "next_class": next_class.name if next_class else None,
        "promote_sections": sections(next_class) if next_class else [],
        "detain_sections": sections(section.school_class),
        "pass_out_problem": pass_out_problem(section),
        "result_term": term.name if term else "",
        "students": students,
    }


@transaction.atomic
def copy_sections(request, from_session, to_session):
    """Give the new session the same sections (name and capacity). Existing ones are kept; teachers are not copied."""
    check_sessions(from_session, to_session)
    created = 0
    for s in Section.objects.filter(session=from_session, school_class__is_active=True):
        _, new = Section.objects.get_or_create(
            session=to_session, school_class=s.school_class, name=s.name, defaults={"capacity": s.capacity})
        created += new
    audit.record(request, "academics.sections_copied", to_session, from_session=from_session.name, created=created)
    return created


@transaction.atomic
def promote(request, section, to_session, rows, assign_roll_numbers=True):
    """Apply decisions: [{"student": id, "decision": promote|detain|pass_out, "section": Section or None}].

    All or nothing: one bad row changes nothing.
    """
    check_sessions(section.session, to_session)
    ids = [r["student"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValidationError("A student is listed twice.")
    next_class = section.school_class.next_class()
    targets = {r["section"].pk for r in rows if r.get("section")}
    # Lock in a fixed order so that two people promoting at once cannot overfill a section or block each other.
    locked = {s.pk: s for s in Section.objects.select_for_update().filter(pk__in=targets).order_by("pk")}
    old = {
        e.student_id: e for e in Enrollment.objects.select_for_update(of=("self",))
        .filter(section=section, student_id__in=ids).select_related("student")
    }
    already = set(Enrollment.objects.filter(session=to_session, student_id__in=ids).values_list("student_id", flat=True))

    joining = {}
    for row in rows:
        enrollment, decision = old.get(row["student"]), row["decision"]
        if enrollment is None:
            raise ValidationError("A student in the list is not in this section. Reload the page.")
        name = enrollment.student.full_name
        if enrollment.student_id in already or enrollment.status != E.ACTIVE or enrollment.student.status != Student.Status.ACTIVE:
            raise ValidationError(f"{name} has already been moved or has left. Reload the page.")
        if decision == PASS_OUT:
            if problem := pass_out_problem(section):
                raise ValidationError(problem)
            continue
        wanted = next_class if decision == PROMOTE else section.school_class
        if wanted is None:
            raise ValidationError(f"There is no class after {section.school_class.name}. Pass {name} out instead.")
        target = locked.get(row["section"].pk) if row.get("section") else None
        if target is None or target.session_id != to_session.pk or target.school_class_id != wanted.pk:
            raise ValidationError(f"Choose a section of {wanted.name} in {to_session.name} for {name}.")
        joining.setdefault(target.pk, []).append(enrollment)

    enrolled_on = max(to_session.start_date, min(timezone.localdate(), to_session.end_date))
    for pk, enrollments in joining.items():
        target = locked[pk]
        members = target.enrollments.filter(status__in=Enrollment.IN_CLASS).count()
        if members + len(enrollments) > target.capacity:
            raise ValidationError(
                f"{target.school_class.name} {target.name} holds {target.capacity} students; it has {members} and "
                f"{len(enrollments)} more were chosen. Raise its capacity or use another section.")
        roll = target.enrollments.aggregate(m=Max("roll_number"))["m"] or 0
        for e in sorted(enrollments, key=lambda e: (e.student.first_name.lower(), e.student.last_name.lower(), e.student_id)):
            roll += 1
            Enrollment.objects.create(
                student=e.student, session=to_session, section=target, enrolled_on=enrolled_on,
                roll_number=roll if assign_roll_numbers else None,
            )

    counts = {PROMOTE: 0, DETAIN: 0, PASS_OUT: 0}
    for row in rows:
        enrollment = old[row["student"]]
        enrollment.status = OLD_STATUS[row["decision"]]
        enrollment.save(update_fields=["status"])
        counts[row["decision"]] += 1
        if row["decision"] == PASS_OUT:
            Student.objects.filter(pk=enrollment.student_id).update(status=Student.Status.ALUMNI)
    audit.record(request, "academics.promoted", section, to_session=to_session.name,
                 decisions={str(r["student"]): r["decision"] for r in rows})
    return counts


@transaction.atomic
def undo(request, section, to_session, student_id):
    """Put one student back as they were, as long as nothing has been recorded for them in the new session."""
    check_sessions(section.session, to_session)
    old = (Enrollment.objects.select_for_update(of=("self",)).select_related("student")
           .filter(section=section, student_id=student_id).first())
    if old is None or old.status not in OLD_STATUS.values():
        raise ValidationError("This student has not been moved.")
    student = old.student
    if student.status == Student.Status.TC_ISSUED:
        raise ValidationError(f"{student.full_name} has a transfer certificate. Cancel it first.")
    if old.status == E.COMPLETED:
        Student.objects.filter(pk=student.pk).update(status=Student.Status.ACTIVE)
    else:
        new = Enrollment.objects.filter(student=student, session=to_session).first()
        if new is None:
            raise ValidationError(f"{student.full_name} was not moved to {to_session.name}.")
        used = [label for label, exists in (
            ("attendance", AttendanceRecord.objects.filter(student=student, section__session=to_session).exists()),
            ("marks", Mark.objects.filter(student=student, assessment__section__session=to_session).exists()),
            ("fee bills", Invoice.objects.filter(student=student, session=to_session)
             .exclude(status=Invoice.Status.CANCELLED).exists()),
            ("concessions", Concession.objects.filter(student=student, session=to_session, status__in=[
                Concession.Status.PENDING, Concession.Status.APPROVED]).exists()),
        ) if exists]
        if used:
            raise ValidationError(f"{student.full_name} already has {', '.join(used)} in {to_session.name}, so this cannot be undone.")
        new.delete()
    old.status = E.ACTIVE
    old.save(update_fields=["status"])
    audit.record(request, "academics.promotion_undone", section, to_session=to_session.name, student=student.pk)
