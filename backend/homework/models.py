from django.conf import settings
from django.db import models
from django.utils import timezone

from core.storage import RandomPath, get_private_storage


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
    notified_at = models.DateTimeField(null=True, blank=True, editable=False, help_text="When parents' apps were told")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name_plural = "homework"

    def __str__(self):
        return f"{self.section} {self.date}: {self.title}"


class HomeworkAttachment(models.Model):
    """A worksheet or a photo of the blackboard."""

    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name="attachments")
    file = models.FileField(upload_to=RandomPath("homework"), storage=get_private_storage)
    content_type = models.CharField(max_length=50)
    name = models.CharField(max_length=100)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.name


class HomeworkRecord(models.Model):
    """One child's side of a post. Made when the child is marked, the post is seen or a parent asks about it."""

    class Status(models.TextChoices):
        DONE = "done", "Done"
        INCOMPLETE = "incomplete", "Incomplete"
        NOT_DONE = "not_done", "Not done"
        EXCUSED = "excused", "Excused"

    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name="records")
    student = models.ForeignKey("students.Student", on_delete=models.CASCADE, related_name="homework_records")
    status = models.CharField(max_length=10, choices=Status.choices, blank=True)
    comment = models.CharField(max_length=500, blank=True)
    marked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    marked_at = models.DateTimeField(null=True, blank=True)
    seen_at = models.DateTimeField(null=True, blank=True, help_text="First shown in a parent's app")
    awaiting_reply = models.BooleanField(default=False, help_text="A parent's question has no answer yet")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["homework", "student"], name="one_record_per_child")]

    def __str__(self):
        return f"{self.student} / {self.homework_id}"


class HomeworkMessage(models.Model):
    """A parent's question about a post, or a teacher's answer."""

    record = models.ForeignKey(HomeworkRecord, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    from_parent = models.BooleanField()
    text = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return self.text[:50]
