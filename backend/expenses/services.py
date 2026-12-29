"""Expense rules: numbering, recording and cancelling."""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from core import audit
from core.models import Counter

from .models import Expense


def financial_year(day):
    """The Indian financial year of a date, April to March, e.g. "2026-27"."""
    start = day.year if day.month >= 4 else day.year - 1
    return f"{start}-{(start + 1) % 100:02d}"


@transaction.atomic
def record(request, **data):
    year = financial_year(data["spent_on"])
    number = Counter.take(f"EXP:{year}")
    expense = Expense.objects.create(voucher_number=f"EXP-{year}-{number:05d}", recorded_by=request.user, **data)
    audit.record(request, "expenses.recorded", expense, amount=str(expense.amount), category=expense.category.name)
    return expense


@transaction.atomic
def cancel(request, expense, reason):
    expense = Expense.objects.select_for_update().get(pk=expense.pk)
    if expense.status == Expense.Status.CANCELLED:
        raise ValidationError("This expense is already cancelled.")
    expense.status = Expense.Status.CANCELLED
    expense.cancelled_by = request.user
    expense.cancelled_at = timezone.now()
    expense.cancel_reason = reason
    expense.save(update_fields=["status", "cancelled_by", "cancelled_at", "cancel_reason"])
    audit.record(request, "expenses.cancelled", expense, reason=reason, amount=str(expense.amount))
    return expense
