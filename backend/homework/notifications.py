"""App notifications about homework. WhatsApp stays behind the per-post tick (messaging/templates.py)."""

import logging
from collections import defaultdict
from datetime import timedelta
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from core.models import SchoolProfile
from messaging.templates import ward_name
from push import service as push

from .models import Homework

logger = logging.getLogger("lkms.push")


def never_breaks(send):
    """A notification that cannot be queued must not undo or fail what the teacher just saved."""
    @wraps(send)
    def safe(*args):
        try:
            with transaction.atomic():
                return send(*args)
        except Exception:
            logger.exception("could not queue homework notification")
    return safe


def _children(section):
    rows = section.enrollments.filter(status__in=section.enrollments.model.IN_CLASS).select_related("student")
    return [e.student for e in rows]


def post_url(student, post):
    return f"/parent/children/{student.pk}?tab=homework&post={post.pk}"


def _label(post):
    return f"{post.subject.name} {post.kind}" if post.subject else post.get_kind_display().lower()


def _summary_hour_passed():
    return timezone.localtime().hour >= settings.HOMEWORK_SUMMARY_HOUR


@never_breaks
def on_posted(post):
    """Tell the parents now, unless the school collects the day's posts into one evening notification."""
    if SchoolProfile.get().homework_evening_summary and not _summary_hour_passed():
        return
    _send([post])


def send_evening_summary():
    """Send what was held for the evening. Called by the `send_push` worker; returns the posts covered."""
    if SchoolProfile.get().homework_evening_summary and not _summary_hour_passed():
        return 0
    held = list(Homework.objects.filter(notified_at__isnull=True, created_at__gte=timezone.now() - timedelta(days=2))
                .select_related("section", "subject"))
    return _send(held)


def _send(posts):
    now = timezone.now()
    # Claim each post first so two workers cannot both announce it.
    posts = [p for p in posts if Homework.objects.filter(pk=p.pk, notified_at__isnull=True).update(notified_at=now)]
    per_child = defaultdict(list)
    for post in posts:
        for student in _children(post.section):
            per_child[student].append(post)
    items = []
    for student, mine in per_child.items():
        if len(mine) == 1:
            post = mine[0]
            items.append((student, f"New {_label(post)} for {ward_name(student)}: {post.title}", post_url(student, post)))
        else:
            lines = "\n".join(f"• {_label(p).capitalize()}: {p.title}" for p in mine)
            items.append((student, f"Homework and diary for {ward_name(student)}:\n{lines}",
                          f"/parent/children/{student.pk}?tab=homework"))
    push.tell_parents(items)
    return len(posts)


@never_breaks
def on_marked(post, student, status_changed_to, comment):
    lines = []
    if status_changed_to:
        lines.append(f"{ward_name(student)}: {_label(post)} \"{post.title}\" marked {status_changed_to.lower()}.")
    else:
        lines.append(f"{ward_name(student)}: teacher's comment on \"{post.title}\".")
    if comment:
        lines.append(f"Teacher: {comment}")
    push.tell_parents([(student, "\n".join(lines), post_url(student, post))])


@never_breaks
def on_reply(post, student, text):
    push.tell_parents([(student, f"Reply about \"{post.title}\": {text}", post_url(student, post))])
