from django.conf import settings
from django.db import models
from django.utils import timezone


class Homework(models.Model):
    """Homework or a class diary note for one section, seen by its parents."""

    class Kind(models.TextChoices):
        HOMEWORK = "homework", "Homework"
        DIARY = "diary", "Class diary"

    section = models.ForeignKey("academics.Section", on_delete=models.PROTECT, related_name="homework")
    subject = models.ForeignKey("academics.Subject", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.HOMEWORK)
    date = models.DateField(default=timezone.localdate, db_index=True, help_text="The class day it belongs to")
    title = models.CharField(max_length=150)
    body = models.TextField(max_length=4000, blank=True)
    due_date = models.DateField(null=True, blank=True)
    send_whatsapp = models.BooleanField(default=False, help_text="Also send to the parents on WhatsApp")
    whatsapp_queued_at = models.DateTimeField(null=True, blank=True, editable=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name_plural = "homework"

    def __str__(self):
        return f"{self.section} {self.date}: {self.title}"
