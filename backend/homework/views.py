from datetime import timedelta

from django.utils import timezone
from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated

from academics.scope import sees_all, teacher_sections
from core import audit
from core.notify import notify
from core.permissions import ReadOrManage

from .models import Homework
from .serializers import HomeworkSerializer

PARENT_DAYS = 60


class HomeworkViewSet(viewsets.ModelViewSet):
    """Homework and class diary. Teachers see and post to their own sections; the office can read all."""

    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "academics.view"
    manage_capability = "homework.post"
    filterset_fields = ["section", "date", "kind"]
    queryset = Homework.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Homework.objects.none()
        qs = Homework.objects.select_related("section__school_class", "subject", "created_by")
        user = self.request.user
        if sees_all(user) or user.role == "office":
            return qs
        return qs.filter(section__in=teacher_sections(user))

    def check_author(self, obj):
        if not sees_all(self.request.user) and obj.created_by_id != self.request.user.pk:
            raise PermissionDenied("You can only change your own posts.")

    def check_section(self, section):
        if not sees_all(self.request.user) and not teacher_sections(self.request.user, section.session).filter(pk=section.pk).exists():
            raise ValidationError({"section": "You do not teach this class."})

    def perform_create(self, serializer):
        self.check_section(serializer.validated_data["section"])
        post = serializer.save(created_by=self.request.user)
        audit.record(self.request, "homework.created", post)
        send_to_parents(post)

    def perform_update(self, serializer):
        self.check_author(serializer.instance)
        self.check_section(serializer.instance.section)
        post = serializer.save()
        audit.record(self.request, "homework.updated", post)
        send_to_parents(post)

    def perform_destroy(self, instance):
        self.check_author(instance)
        audit.record(self.request, "homework.deleted", instance)
        instance.delete()


def send_to_parents(post):
    """Queue the post on WhatsApp once, one message per child in the class."""
    if not post.send_whatsapp or post.whatsapp_queued_at:
        return
    notify("homework.posted", homework=post)
    post.whatsapp_queued_at = timezone.now()
    Homework.objects.filter(pk=post.pk).update(whatsapp_queued_at=post.whatsapp_queued_at)


def parent_homework(section):
    """What parents of `section` see: the last two months."""
    since = timezone.localdate() - timedelta(days=PARENT_DAYS)
    return Homework.objects.filter(section=section, date__gte=since).select_related("subject")[:100]
