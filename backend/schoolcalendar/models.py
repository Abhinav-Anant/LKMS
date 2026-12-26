from django.conf import settings
from django.db import models


class CalendarEntry(models.Model):
    """A holiday or an event on the school calendar, for one day or a run of days."""

    class Kind(models.TextChoices):
        HOLIDAY = "holiday", "Holiday"
        EVENT = "event", "Event"

    title = models.CharField(max_length=100)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.HOLIDAY)
    start_date = models.DateField(db_index=True)
    end_date = models.DateField(db_index=True)
    students_only = models.BooleanField(default=False, help_text="A holiday for students while staff still come in")
    description = models.CharField(max_length=300, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_date", "title"]
        verbose_name_plural = "calendar entries"
        constraints = [
            models.CheckConstraint(condition=models.Q(end_date__gte=models.F("start_date")), name="calendar_end_not_before_start"),
        ]

    def __str__(self):
        return f"{self.title} ({self.start_date})"
