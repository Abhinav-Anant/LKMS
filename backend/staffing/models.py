from django.conf import settings
from django.db import models

STAFF_ROLES = ("admin", "principal", "office", "accountant", "teacher")


class StaffMember(models.Model):
    """Someone on the staff register: a staff login, or a helper (peon, driver, ayah) with none."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE, related_name="staff_member"
    )
    name = models.CharField(max_length=150, blank=True, help_text="Only for staff without a login")
    job_title = models.CharField(max_length=60, blank=True)
    on_register = models.BooleanField(default=True)

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return str(self.user) if self.user else self.name

    @property
    def title(self):
        return self.job_title or (self.user.get_role_display() if self.user else "")

    @classmethod
    def for_user(cls, user):
        return cls.objects.get_or_create(user=user)[0]

    @classmethod
    def sync(cls):
        """Give every active staff login a place on the register."""
        from django.contrib.auth import get_user_model

        missing = get_user_model().objects.filter(role__in=STAFF_ROLES, is_active=True, staff_member__isnull=True)
        cls.objects.bulk_create([cls(user=u) for u in missing], ignore_conflicts=True)

    @classmethod
    def current(cls):
        """Everyone who should appear on today's register, by name."""
        cls.sync()
        qs = cls.objects.filter(on_register=True).exclude(user__is_active=False).select_related("user")
        return sorted(qs, key=lambda m: (m.display_name.lower(), m.pk))


class StaffAttendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        LATE = "late", "Late"
        HALF_DAY = "half_day", "Half day"
        ABSENT = "absent", "Absent"
        LEAVE = "leave", "On leave"

    # Statuses that mean some of the person's periods may need cover.
    AWAY = (Status.ABSENT, Status.LEAVE, Status.HALF_DAY)

    staff = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name="attendance")
    date = models.DateField(db_index=True)
    status = models.CharField(max_length=10, choices=Status.choices)
    note = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date"]
        constraints = [models.UniqueConstraint(fields=["staff", "date"], name="one_staff_attendance_per_day")]

    def __str__(self):
        return f"{self.staff} {self.date}: {self.get_status_display()}"


class LeaveType(models.Model):
    name = models.CharField(max_length=60, unique=True)
    days_per_year = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Blank means no limit")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.name


class LeaveRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Waiting for approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"

    OPEN = (Status.PENDING, Status.APPROVED)

    staff = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name="leave_requests")
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, related_name="requests")
    start_date = models.DateField()
    end_date = models.DateField()
    half_day = models.BooleanField(default=False)
    days = models.DecimalField(max_digits=5, decimal_places=1, help_text="Working days, counted when applied")
    reason = models.CharField(max_length=300)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, db_index=True)
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date", "-pk"]

    def __str__(self):
        return f"{self.staff} {self.leave_type} {self.start_date} to {self.end_date}"


class Substitution(models.Model):
    """Who covers one section's period on one date for an absent teacher."""

    date = models.DateField(db_index=True)
    section = models.ForeignKey("academics.Section", on_delete=models.CASCADE, related_name="substitutions")
    period = models.ForeignKey("academics.PeriodSlot", on_delete=models.PROTECT, related_name="+")
    subject = models.ForeignKey("academics.Subject", on_delete=models.PROTECT, related_name="+")
    absent = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name="covered")
    substitute = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name="covering")
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "period__number", "section"]
        constraints = [
            models.UniqueConstraint(fields=["date", "section", "period"], name="one_substitute_per_period"),
            models.UniqueConstraint(fields=["date", "substitute", "period"], name="one_cover_per_teacher_period"),
        ]

    def __str__(self):
        return f"{self.substitute} covers {self.section} P{self.period.number} on {self.date}"
