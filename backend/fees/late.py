"""Late fees: how much, adding them to overdue invoices, and waiving them.

The school's rule is set in School settings > Fee payments. The daily reminder job applies it.
"""

from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from core import audit
from core.models import SchoolProfile

from .models import Invoice, UpiSubmission

ZERO = Decimal("0")
OPEN = [Invoice.Status.UNPAID, Invoice.Status.PARTLY_PAID]


def fee_for(school, due_date, on):
    """The late fee owed on `on` for a bill due on `due_date`."""
    days = (on - due_date).days - school.late_fee_grace_days
    if days <= 0:
        return ZERO
    times = {"once": 1, "daily": days, "monthly": (days - 1) // 30 + 1}.get(school.late_fee_kind, 0)
    fee = school.late_fee_amount * times
    return min(fee, school.late_fee_max) if school.late_fee_max else fee


def apply_late_fees():
    """Raise the late fee on overdue invoices. Never lowers one. Returns how many changed.

    RTE children are not charged, and nor is a bill while the school is still checking a UPI payment for it.
    """
    school = SchoolProfile.get()
    if school.late_fee_kind == "off" or not school.late_fee_amount:
        return 0
    today = timezone.localdate()
    ids = list(
        Invoice.objects.filter(status__in=OPEN, late_fee_waived=False, student__is_rte=False,
                               due_date__lt=today - timedelta(days=school.late_fee_grace_days))
        .exclude(upi_submissions__status=UpiSubmission.Status.PENDING)
        .values_list("pk", flat=True)
    )
    changed = 0
    for pk in ids:
        with transaction.atomic():
            invoice = Invoice.objects.select_for_update().get(pk=pk)
            fee = fee_for(school, invoice.due_date, today)
            if invoice.status in OPEN and not invoice.late_fee_waived and fee > invoice.late_fee:
                invoice.late_fee = fee
                invoice.save(update_fields=["late_fee", "updated_at"])
                changed += 1
    return changed


@transaction.atomic
def waive(request, invoice, reason):
    """Remove the unpaid late fee and stop charging one on this invoice."""
    invoice = Invoice.objects.select_for_update().get(pk=invoice.pk)
    if invoice.status not in OPEN:
        raise ValidationError("There is nothing left to waive on this invoice.")
    already_paid = max(invoice.amount_paid - (invoice.net_amount - invoice.late_fee), ZERO)
    waived = invoice.late_fee - already_paid
    invoice.late_fee, invoice.late_fee_waived = already_paid, True
    invoice.refresh_status()
    invoice.save(update_fields=["late_fee", "late_fee_waived", "status", "updated_at"])
    audit.record(request, "fees.late_fee_waived", invoice, reason=reason, amount=str(waived))
    return invoice
