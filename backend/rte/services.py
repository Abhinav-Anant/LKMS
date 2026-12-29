import re
from collections import Counter, defaultdict
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from academics.models import Enrollment
from attendance.models import AttendanceRecord
from core import audit
from fees.models import FeeAmount, Invoice
from students.models import Student

from .models import RteClaim, RteRate, RteSeat

ZERO = Decimal("0")
LAST_FREE_CLASS = 8


def past_last_free_class(school_class) -> bool:
    """True for Class 9 and above, where the free seat no longer applies."""
    match = re.search(r"\d+", school_class.name if school_class else "")
    return bool(match) and int(match.group()) > LAST_FREE_CLASS


@transaction.atomic
def open_seat(request, student, **details):
    """Put a child on an RTE seat (or reopen an ended one)."""
    seat = RteSeat.objects.select_for_update().filter(student=student).first()
    if seat and seat.is_open:
        raise ValueError("This child is already on an RTE seat.")
    seat = seat or RteSeat(student=student)
    for name, value in details.items():
        setattr(seat, name, value)
    seat.ended_on, seat.end_reason, seat.marked_by = None, "", request.user
    seat.save()
    Student.objects.filter(pk=student.pk).update(is_rte=True)
    audit.record(request, "rte.seat_opened", seat)
    return seat


@transaction.atomic
def end_seat(request, seat, reason, ended_on=None):
    seat = RteSeat.objects.select_for_update().get(pk=seat.pk)
    if not seat.is_open:
        raise ValueError("This RTE seat has already ended.")
    seat.ended_on, seat.end_reason = ended_on or timezone.localdate(), reason
    seat.save(update_fields=["ended_on", "end_reason"])
    Student.objects.filter(pk=seat.student_id).update(is_rte=False)
    audit.record(request, "rte.seat_ended", seat, reason=reason)
    return seat


def class_fees(session) -> dict:
    """{class id: fee for the year}, leaving out one-time charges for new students."""
    rows = (FeeAmount.objects.filter(installment__session=session, fee_head__is_active=True,
                                     fee_head__new_students_only=False)
            .order_by().values("school_class").annotate(total=Sum("amount")))  # no default ordering, or it splits the sum
    return {r["school_class"]: r["total"] for r in rows}


def entitlement(unit_cost, class_fee):
    """What the state repays for a child in a year: the lower of its own amount and the school's fee."""
    if unit_cost is None or not class_fee:
        return None
    return min(unit_cost, class_fee)


def session_entitlement(seat, session):
    rate = RteRate.objects.filter(session=session).first()
    enrollment = Enrollment.objects.filter(student=seat.student, session=session).select_related("section").first()
    if not rate or not enrollment:
        return None
    return entitlement(rate.unit_cost, class_fees(session).get(enrollment.section.school_class_id))


def report(session):
    """One row per child who holds, or has claims for, an RTE seat in `session`."""
    claims = defaultdict(list)
    for claim in RteClaim.objects.filter(session=session).select_related("session"):
        claims[claim.seat_id].append(claim)
    enrollments = {
        e.student_id: e for e in Enrollment.objects.filter(session=session, student__rte_seat__isnull=False)
        .select_related("section__school_class")
    }
    attendance = defaultdict(Counter)
    for student_id, status in (AttendanceRecord.objects.filter(section__session=session, student__rte_seat__isnull=False)
                               .values_list("student_id", "status")):
        attendance[student_id][status] += 1
    unpaid = defaultdict(lambda: ZERO)
    for invoice in (Invoice.objects.filter(student__is_rte=True, status__in=["unpaid", "partly_paid"])):
        unpaid[invoice.student_id] += invoice.balance
    rate = RteRate.objects.filter(session=session).first()
    fees = class_fees(session)

    rows = []
    for seat in RteSeat.objects.select_related("student", "entry_session", "entry_class"):
        enrollment = enrollments.get(seat.student_id)
        mine = claims.get(seat.pk, [])
        if not mine and not (seat.is_open and enrollment):
            continue
        school_class = enrollment.section.school_class if enrollment else None
        fee = fees.get(school_class.pk) if school_class else None
        days = attendance[seat.student_id]
        marked = sum(days.values())
        rows.append({
            "seat": seat,
            "class_label": f"{school_class.name} {enrollment.section.name}" if enrollment else "",
            "class_fee": fee,
            "entitlement": entitlement(rate.unit_cost if rate else None, fee),
            "claimed": sum((c.claimed_amount for c in mine), ZERO),
            "received": sum((c.received_amount or ZERO for c in mine), ZERO),
            "claims": mine,
            "days_present": days["present"] + days["late"],
            "days_marked": marked,
            "past_last_free_class": seat.is_open and past_last_free_class(school_class),
            "unpaid_invoices": unpaid.get(seat.student_id, ZERO),
        })
    return rate, rows
