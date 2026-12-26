"""Children on a free seat under section 12(1)(c) of the Right to Education Act,
and what the school claims back from the state for them."""

from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

MONEY = {"max_digits": 10, "decimal_places": 2}
USER = {"to": settings.AUTH_USER_MODEL, "null": True, "blank": True, "on_delete": models.SET_NULL, "related_name": "+"}


class RteSeat(models.Model):
    """One child's RTE seat. `Student.is_rte` is true while the seat is open."""

    student = models.OneToOneField("students.Student", on_delete=models.PROTECT, related_name="rte_seat")
    entry_session = models.ForeignKey("academics.AcademicSession", on_delete=models.PROTECT, related_name="+")
    entry_class = models.ForeignKey("academics.SchoolClass", on_delete=models.PROTECT, related_name="+")
    application_reference = models.CharField(max_length=50, blank=True, help_text="Application number on the RTE portal")
    documents_verified_on = models.DateField(null=True, blank=True)
    documents_verified_by = models.CharField(max_length=100, blank=True)
    ended_on = models.DateField(null=True, blank=True)
    end_reason = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey(**USER)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["student__first_name", "student__last_name"]

    def __str__(self):
        return f"RTE seat of {self.student.full_name}"

    @property
    def is_open(self):
        return self.ended_on is None


class RteRate(models.Model):
    """The state's per-child amount for a session, entered by the school from the government order."""

    session = models.OneToOneField("academics.AcademicSession", on_delete=models.PROTECT, related_name="rte_rate")
    unit_cost = models.DecimalField(**MONEY, validators=[MinValueValidator(Decimal("1"))])

    def __str__(self):
        return f"RTE amount {self.session.name}: {self.unit_cost}"


class RteClaim(models.Model):
    """One instalment claimed from the government for one child, and what came in."""

    seat = models.ForeignKey(RteSeat, on_delete=models.PROTECT, related_name="claims")
    session = models.ForeignKey("academics.AcademicSession", on_delete=models.PROTECT, related_name="+")
    instalment = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    claimed_amount = models.DecimalField(**MONEY, validators=[MinValueValidator(Decimal("0.01"))])
    claimed_on = models.DateField()
    reference = models.CharField(max_length=100, blank=True, help_text="Bill or portal reference")
    received_amount = models.DecimalField(**MONEY, null=True, blank=True, validators=[MinValueValidator(Decimal("0"))])
    received_on = models.DateField(null=True, blank=True)
    note = models.CharField(max_length=200, blank=True, help_text="e.g. why less was paid")
    recorded_by = models.ForeignKey(**USER)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["session", "instalment"]
        constraints = [
            models.UniqueConstraint(fields=["seat", "session", "instalment"], name="one_claim_per_instalment"),
        ]

    def __str__(self):
        return f"Claim {self.instalment} {self.session.name} for {self.seat.student.full_name}"
