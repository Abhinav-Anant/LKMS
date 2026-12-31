"""The homework diary as parents see it. The views in portal/views.py check whose child it is."""

from datetime import date, timedelta

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import NotFound, Throttled, ValidationError

from .models import Homework, HomeworkMessage, HomeworkRecord
from .serializers import ParentHomeworkSerializer

PAGE_SIZE = 20
MESSAGES_A_DAY = 10


class SeenSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False, max_length=PAGE_SIZE)


class QuestionSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=500)


def posts_for(child):
    """Every post for every class the child has been in, and any they were marked on."""
    sections = child.enrollments.values("section_id")
    mine = HomeworkRecord.objects.filter(student=child).values("homework_id")
    return Homework.objects.filter(Q(section_id__in=sections) | Q(pk__in=mine))


def _month(value):
    try:
        year, month = (int(part) for part in value.split("-"))
        return date(year, month, 1)
    except (ValueError, TypeError):
        raise ValidationError({"month": "Use the form YYYY-MM."}) from None


def _number(params, name, default=None):
    raw = params.get(name)
    if not raw:
        return default
    if not raw.isdigit():
        raise ValidationError({name: "Enter a number."})
    return int(raw)


def diary(child, params):
    """One page of the history, newest first, with the month's done / not done totals."""
    everything = posts_for(child)
    posts = everything
    month = _month(params["month"]) if params.get("month") else None
    if month:
        posts = posts.filter(date__year=month.year, date__month=month.month)
    if subject := _number(params, "subject"):
        posts = posts.filter(subject_id=subject)
    if text := params.get("search", "").strip():
        posts = posts.filter(Q(title__icontains=text) | Q(body__icontains=text))
    if only := _number(params, "post"):
        posts = posts.filter(pk=only)
    page = max(_number(params, "page", 1), 1)
    count = posts.count()
    rows = list(posts.select_related("subject").prefetch_related("attachments")
                .order_by("-date", "-created_at")[(page - 1) * PAGE_SIZE:page * PAGE_SIZE])
    records = {r.homework_id: r for r in HomeworkRecord.objects.filter(student=child, homework__in=rows)
               .prefetch_related("messages")}

    totals_month = month or timezone.localdate().replace(day=1)
    totals = HomeworkRecord.objects.filter(
        student=child, homework__date__year=totals_month.year, homework__date__month=totals_month.month,
    ).aggregate(**{s.value: Count("id", filter=Q(status=s.value)) for s in HomeworkRecord.Status})
    subjects = everything.filter(subject__isnull=False).values_list("subject_id", "subject__name").distinct()
    return {
        "count": count,
        "has_more": page * PAGE_SIZE < count,
        "results": ParentHomeworkSerializer(rows, many=True, context={"records": records}).data,
        "summary": {"month": totals_month.strftime("%Y-%m"), **totals},
        "subjects": [{"id": pk, "name": name} for pk, name in sorted(set(subjects), key=lambda s: s[1])],
    }


def mark_seen(child, ids):
    now = timezone.now()
    found = list(posts_for(child).filter(pk__in=ids).values_list("pk", flat=True))
    HomeworkRecord.objects.bulk_create([HomeworkRecord(homework_id=pk, student=child) for pk in found],
                                       ignore_conflicts=True)
    HomeworkRecord.objects.filter(student=child, homework_id__in=found, seen_at__isnull=True).update(seen_at=now)


def ask(child, post_id, user, text):
    post = posts_for(child).filter(pk=post_id).first()
    if post is None:
        raise NotFound("Homework not found.")
    with transaction.atomic():
        record, _ = HomeworkRecord.objects.select_for_update().get_or_create(homework=post, student=child)
        today = record.messages.filter(from_parent=True, created_at__gte=timezone.now() - timedelta(days=1))
        if today.count() >= MESSAGES_A_DAY:
            raise Throttled(detail="You have sent many messages about this today. Please call the school.")
        HomeworkMessage.objects.create(record=record, author=user, from_parent=True, text=text)
        record.awaiting_reply = True
        record.save(update_fields=["awaiting_reply"])


def attachment_for(child, post_id, attachment_id):
    post = posts_for(child).filter(pk=post_id).first()
    found = post.attachments.filter(pk=attachment_id).first() if post else None
    if found is None:
        raise NotFound("File not found.")
    return found
