from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Max, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from academics.models import Section, TeachingAssignment
from academics.scope import sees_all, teacher_sections
from core import audit
from core.notify import notify
from core.permissions import ReadOrManage, has_capability
from core.storage import private_file_response

from . import notifications
from .models import Homework, HomeworkAttachment, HomeworkMessage, HomeworkRecord
from .serializers import (
    AttachmentUploadSerializer,
    HomeworkSerializer,
    MessageSerializer,
    RegisterSerializer,
    ReplySerializer,
)

MAX_ATTACHMENTS = 5
OVERVIEW_DAYS = 30


def reads_everything(user):
    return sees_all(user) or user.role == "office"


class HomeworkViewSet(viewsets.ModelViewSet):
    """Homework and class diary. Teachers see and post to their own sections; the office can read all."""

    serializer_class = HomeworkSerializer
    permission_classes = [IsAuthenticated, ReadOrManage]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    view_capability = "academics.view"
    manage_capability = "homework.post"
    filter_backends = [*viewsets.ModelViewSet.filter_backends, SearchFilter]
    filterset_fields = {"section": ["exact"], "date": ["exact", "gte", "lte"], "kind": ["exact"], "subject": ["exact"]}
    search_fields = ["title", "body"]
    queryset = Homework.objects.none()

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Homework.objects.none()
        qs = Homework.objects.select_related("section__school_class", "subject", "created_by").prefetch_related("attachments")
        status_of = HomeworkRecord.Status
        qs = qs.annotate(
            done_count=Count("records", filter=Q(records__status=status_of.DONE)),
            incomplete_count=Count("records", filter=Q(records__status=status_of.INCOMPLETE)),
            not_done_count=Count("records", filter=Q(records__status=status_of.NOT_DONE)),
            seen_count=Count("records", filter=Q(records__seen_at__isnull=False)),
            question_count=Count("records", filter=Q(records__awaiting_reply=True)),
        ).order_by("-date", "-created_at")  # aggregation drops the model's default ordering
        user = self.request.user
        if reads_everything(user):
            return qs
        return qs.filter(section__in=teacher_sections(user))

    def may_mark(self, post):
        """The author, the class teacher, the subject's teacher, or the admin and principal."""
        user = self.request.user
        if not has_capability(user, "homework.post"):
            return False
        if sees_all(user) or post.created_by_id == user.pk or post.section.class_teacher_id == user.pk:
            return True
        return post.subject_id is not None and TeachingAssignment.objects.filter(
            teacher=user, section=post.section_id, subject=post.subject_id).exists()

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
        notifications.on_posted(post)

    def perform_update(self, serializer):
        self.check_author(serializer.instance)
        self.check_section(serializer.instance.section)
        post = serializer.save()
        audit.record(self.request, "homework.updated", post)
        send_to_parents(post)

    def perform_destroy(self, instance):
        self.check_author(instance)
        marked = instance.records.filter(~Q(status="") | ~Q(comment="") | Q(messages__isnull=False)).exists()
        if marked and not sees_all(self.request.user):
            raise PermissionDenied("Children have been marked on this post. Ask the principal to delete it.")
        audit.record(self.request, "homework.deleted", instance)
        files = [a.file for a in instance.attachments.all()]
        instance.delete()
        transaction.on_commit(lambda: [f.delete(save=False) for f in files])

    def _register(self, post):
        """Everyone in the class, plus anyone with a record who has since left it."""
        in_class = post.section.enrollments.filter(status__in=post.section.enrollments.model.IN_CLASS)
        records = {r.student_id: r for r in post.records.select_related("student").prefetch_related("messages")}
        rows = {e.student_id: (e.roll_number, e.student) for e in in_class.select_related("student")}
        for pk, record in records.items():
            rows.setdefault(pk, (None, record.student))
        children = []
        for pk, (roll, student) in sorted(rows.items(), key=lambda r: (r[1][0] is None, r[1][0] or 0, r[1][1].full_name)):
            record = records.get(pk)
            children.append({
                "student": pk, "name": student.full_name, "roll_number": roll,
                "status": record.status if record else "", "comment": record.comment if record else "",
                "seen_at": record.seen_at if record else None,
                "awaiting_reply": bool(record and record.awaiting_reply),
                "messages": MessageSerializer(record.messages.all(), many=True).data if record else [],
            })
        return {"students": children}

    @extend_schema(methods=["GET"], responses=RegisterSerializer)
    @extend_schema(methods=["PUT"], request=RegisterSerializer, responses=RegisterSerializer)
    @action(detail=True, methods=["get", "put"])
    def register(self, request, pk=None):
        """Who did the homework, the teacher's comments, who has seen it and parents' questions."""
        post = self.get_object()
        if not (self.may_mark(post) or reads_everything(request.user)):
            raise PermissionDenied("You do not teach this subject in this class.")
        if request.method == "PUT":
            if not self.may_mark(post):
                raise PermissionDenied("You do not teach this subject in this class.")
            data = RegisterSerializer(data=request.data)
            data.is_valid(raise_exception=True)
            self._mark(post, data.validated_data["students"])
        return Response(self._register(post))

    def _mark(self, post, entries):
        allowed = {row["student"] for row in self._register(post)["students"]}
        if any(e["student"] not in allowed for e in entries):
            raise ValidationError({"students": "A child on this list is not in this class."})
        with transaction.atomic():
            for entry in entries:
                record, _ = HomeworkRecord.objects.select_for_update().get_or_create(
                    homework=post, student_id=entry["student"])
                new_status = entry.get("status", record.status)
                comment = entry.get("comment", record.comment).strip()
                if new_status and post.kind != Homework.Kind.HOMEWORK:
                    raise ValidationError({"students": "Only homework can be marked done; a diary note takes comments."})
                if (new_status, comment) == (record.status, record.comment):
                    continue
                poor = (HomeworkRecord.Status.INCOMPLETE, HomeworkRecord.Status.NOT_DONE)
                alert_status = new_status != record.status and new_status in poor
                alert_comment = comment != record.comment and bool(comment)
                record.status, record.comment = new_status, comment
                record.marked_by, record.marked_at = self.request.user, timezone.now()
                record.save(update_fields=["status", "comment", "marked_by", "marked_at"])
                if alert_status or alert_comment:
                    notifications.on_marked(
                        post, record.student, record.get_status_display() if alert_status else "", comment)
            audit.record(self.request, "homework.marked", post)

    @extend_schema(request=ReplySerializer, responses=RegisterSerializer)
    @action(detail=True, methods=["post"])
    def reply(self, request, pk=None):
        post = self.get_object()
        if not self.may_mark(post):
            raise PermissionDenied("You do not teach this subject in this class.")
        data = ReplySerializer(data=request.data)
        data.is_valid(raise_exception=True)
        record = post.records.filter(student_id=data.validated_data["student"], messages__isnull=False).first()
        if record is None:
            raise ValidationError({"student": "There is no question from this child's parents."})
        HomeworkMessage.objects.create(record=record, author=request.user, from_parent=False, text=data.validated_data["text"])
        HomeworkRecord.objects.filter(pk=record.pk).update(awaiting_reply=False)
        notifications.on_reply(post, record.student, data.validated_data["text"])
        audit.record(request, "homework.replied", post)
        return Response(self._register(post), status=status.HTTP_201_CREATED)

    @extend_schema(request={"multipart/form-data": AttachmentUploadSerializer}, responses=HomeworkSerializer)
    @action(detail=True, methods=["post"])
    def attachments(self, request, pk=None):
        post = self.get_object()
        self.check_author(post)
        data = AttachmentUploadSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        if post.attachments.count() >= MAX_ATTACHMENTS:
            raise ValidationError({"file": f"A post can have {MAX_ATTACHMENTS} files at most."})
        HomeworkAttachment.objects.create(homework=post, **data.validated_data)
        audit.record(request, "homework.file_added", post)
        return Response(self.get_serializer(self.get_queryset().get(pk=post.pk)).data, status=status.HTTP_201_CREATED)

    @extend_schema(responses={(200, "application/octet-stream"): OpenApiTypes.BINARY})
    @action(detail=True, methods=["get", "delete"], url_path=r"attachments/(?P<attachment_id>\d+)")
    def attachment(self, request, pk=None, attachment_id=None):
        post = self.get_object()
        found = get_object_or_404(post.attachments, pk=attachment_id)
        if request.method == "DELETE":
            self.check_author(post)
            audit.record(request, "homework.file_removed", post)
            file = found.file
            found.delete()
            transaction.on_commit(lambda: file.delete(save=False))
            return Response(status=status.HTTP_204_NO_CONTENT)
        return attachment_response(found)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=False, methods=["get"])
    def questions(self, request):
        """Posts with a parent's question still to be answered, among those this person may answer."""
        waiting = [p for p in self.get_queryset().filter(question_count__gt=0)[:100] if self.may_mark(p)]
        return Response([
            {"id": p.pk, "section": p.section_id, "section_label": f"{p.section.school_class.name} {p.section.name}",
             "title": p.title, "count": p.question_count}
            for p in waiting
        ])

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=False, methods=["get"])
    def overview(self, request):
        """For the principal and office: what each class was given, and who often misses it."""
        if not reads_everything(request.user):
            raise PermissionDenied("This summary is for the principal and office.")
        today = timezone.localdate()
        start = _day(request, "from", today - timedelta(days=OVERVIEW_DAYS))
        end = _day(request, "to", today)
        posts = Homework.objects.filter(date__range=(start, end))
        by_section = {
            row["section"]: row for row in posts.values("section").annotate(posts=Count("id"), last=Max("date"))
        }
        S = HomeworkRecord.Status
        missed = (HomeworkRecord.objects.filter(homework__in=posts).values(
            "student", "student__first_name", "student__last_name",
            "homework__section__school_class__name", "homework__section__name")
            .annotate(not_done=Count("id", filter=Q(status=S.NOT_DONE)),
                      incomplete=Count("id", filter=Q(status=S.INCOMPLETE)),
                      marked=Count("id", filter=Q(status__in=[S.DONE, S.INCOMPLETE, S.NOT_DONE])))
            .filter(Q(not_done__gt=0) | Q(incomplete__gt=0)).order_by("-not_done", "-incomplete", "student")[:30])
        sections = Section.objects.filter(session__start_date__lte=today, session__end_date__gte=today).select_related(
            "school_class").order_by("school_class__order", "name")
        return Response({
            "from": start, "to": end,
            "sections": [
                {"id": s.pk, "label": f"{s.school_class.name} {s.name}", "posts": by_section.get(s.pk, {}).get("posts", 0),
                 "last_posted": by_section.get(s.pk, {}).get("last")}
                for s in sections
            ],
            "students": [
                {"student": m["student"],
                 "name": " ".join(filter(None, (m["student__first_name"], m["student__last_name"]))),
                 "class_label": f"{m['homework__section__school_class__name']} {m['homework__section__name']}",
                 "not_done": m["not_done"], "incomplete": m["incomplete"], "marked": m["marked"]}
                for m in missed
            ],
        })


def _day(request, name, default):
    raw = request.query_params.get(name)
    if not raw:
        return default
    try:
        day = parse_date(raw)
    except ValueError:
        day = None
    if day is None:
        raise ValidationError({name: "Enter a date as YYYY-MM-DD."})
    return day


def attachment_response(attachment):
    try:
        return private_file_response(attachment.file, attachment.content_type, f"homework-{attachment.pk}.{attachment.file.name.rsplit('.', 1)[-1]}")
    except FileNotFoundError:
        raise NotFound("The file is missing.") from None


def send_to_parents(post):
    """Queue the post on WhatsApp once, one message per child in the class."""
    if not post.send_whatsapp or post.whatsapp_queued_at:
        return
    notify("homework.posted", homework=post)
    post.whatsapp_queued_at = timezone.now()
    Homework.objects.filter(pk=post.pk).update(whatsapp_queued_at=post.whatsapp_queued_at)
