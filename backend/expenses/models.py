from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower

from core.storage import RandomPath, get_private_storage


class ExpenseCategory(models.Model):
    """What money was spent on, e.g. Salaries, Rent. Retired, never deleted."""

    name = models.CharField(max_length=60)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "expense categories"
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_expense_category_name")]

    def __str__(self):
        return self.name


class Expense(models.Model):
    """One payment made by the school. Never edited or deleted: cancelled and entered again."""

    class Mode(models.TextChoices):
        CASH = "cash", "Cash"
        CHEQUE = "cheque", "Cheque"
        BANK_TRANSFER = "bank_transfer", "Bank transfer"
        UPI = "upi", "UPI"

    class Status(models.TextChoices):
        RECORDED = "recorded", "Recorded"
        CANCELLED = "cancelled", "Cancelled"

    voucher_number = models.CharField(max_length=30, unique=True)
    spent_on = models.DateField(db_index=True)
    category = models.ForeignKey(ExpenseCategory, on_delete=models.PROTECT, related_name="expenses")
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    mode = models.CharField(max_length=15, choices=Mode.choices)
    paid_to = models.CharField(max_length=100)
    description = models.CharField(max_length=200)
    reference = models.CharField(max_length=100, blank=True, help_text="Cheque number or transaction reference")
    bill = models.FileField(upload_to=RandomPath("expense-bills"), storage=get_private_storage, blank=True)
    bill_type = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.RECORDED, db_index=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["-spent_on", "-id"]

    def __str__(self):
        return f"{self.voucher_number} Rs {self.amount}"
