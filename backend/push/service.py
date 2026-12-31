"""Queue and send app notifications to parents.

`queue()` is called by `core.notify` with the WhatsApp rows it just made, so every parent
message also reaches the app. It only writes rows; the `send_push` worker delivers them.
"""

import json
import logging
from collections import defaultdict
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from pywebpush import WebPushException, webpush
from requests import RequestException

from core.models import SchoolProfile
from messaging.models import OutgoingMessage
from messaging.outbox import in_quiet_hours
from messaging.templates import FOOTER
from students.models import StudentGuardian

from . import keys
from .models import PushMessage, PushSubscription

logger = logging.getLogger("lkms.push")

MAX_ATTEMPTS = 5
BACKOFF_MINUTES = [1, 5, 15, 60]
GIVE_UP_AFTER = timedelta(days=1)
KEEP_FOR = timedelta(days=7)
BATCH = 200
S = PushMessage.Status


def _page(row):
    if row.event == "notice.published":
        return "/parent/notices"
    return f"/parent/children/{row.student_id}" if row.student_id else "/parent"


def _message(subscription, title, body, url):
    return PushMessage(subscription=subscription, title=title, body=body[:1000], url=url,
                       next_attempt_at=timezone.now())


def queue(rows):
    """Copy queued WhatsApp alerts to the devices of the parents they are for. Returns the rows created."""
    # Sign-in codes are never shown on a lock screen.
    # Homework is sent by homework/notifications.py, whether or not it also goes on WhatsApp.
    rows = [r for r in rows if r.kind == OutgoingMessage.Kind.ALERT and r.event != "homework.posted"]
    if not rows:
        return []
    devices = {}
    for sub in PushSubscription.objects.filter(
        user__role="parent", user__is_active=True, user__phone__in={r.phone for r in rows},
    ).select_related("user"):
        devices.setdefault(sub.user.phone, []).append(sub)
    if not devices:
        return []
    school = SchoolProfile.get().name
    return PushMessage.objects.bulk_create([
        _message(sub, school, row.text.removeprefix(f"{school}: ").removesuffix(FOOTER), _page(row))
        for row in rows for sub in devices.get(row.phone, [])
    ])


def tell_parents(items):
    """App-only notifications: `items` are (student, body, url). Goes to every guardian who uses the app."""
    if not items:
        return []
    phones = defaultdict(set)
    for link in StudentGuardian.objects.filter(student__in=[s for s, _, _ in items]).select_related("guardian"):
        phones[link.student_id].add(link.guardian.phone)
    devices = defaultdict(list)
    for sub in PushSubscription.objects.filter(
        user__role="parent", user__is_active=True, user__phone__in=set().union(*phones.values()) if phones else set(),
    ).select_related("user"):
        devices[sub.user.phone].append(sub)
    school = SchoolProfile.get().name
    return PushMessage.objects.bulk_create([
        _message(sub, school, body, url)
        for student, body, url in items for phone in phones[student.pk] for sub in devices.get(phone, [])
    ])


def welcome(subscription):
    """Confirms to the parent that notifications reach this device."""
    _message(subscription, SchoolProfile.get().name, "Notifications from the school are on.", "/parent").save()


def _contact():
    """Push services want a way to reach the sender."""
    if settings.FRONTEND_BASE_URL.startswith("https://"):
        return settings.FRONTEND_BASE_URL
    return f"mailto:{SchoolProfile.get().email or 'admin@example.com'}"


def deliver(subscription, payload, contact):
    webpush(
        subscription_info={"endpoint": subscription.endpoint,
                           "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth}},
        data=json.dumps(payload), vapid_private_key=keys.private_key(), vapid_claims={"sub": contact},
        ttl=int(GIVE_UP_AFTER.total_seconds()), timeout=10,
    )


def send_one(row, contact):
    """Returns True if the notification was handed to the push service."""
    now = timezone.now()
    # Claim it, so two workers cannot send the same notification.
    claimed = PushMessage.objects.filter(pk=row.pk, status=S.QUEUED, next_attempt_at=row.next_attempt_at).update(
        next_attempt_at=now + timedelta(minutes=5))
    if not claimed:
        return False
    try:
        deliver(row.subscription, {"title": row.title, "body": row.body, "url": row.url}, contact)
    except (WebPushException, RequestException, ValueError) as err:
        status = getattr(getattr(err, "response", None), "status_code", None)
        if status in (404, 410) or isinstance(err, ValueError):
            # The parent removed the app or blocked notifications, or the keys are unusable.
            PushSubscription.objects.filter(pk=row.subscription_id).delete()
            return False
        attempts = row.attempts + 1
        logger.warning("push failed (attempt %s): %s", attempts, err)
        if attempts >= MAX_ATTEMPTS:
            PushMessage.objects.filter(pk=row.pk).update(status=S.FAILED, attempts=attempts)
        else:
            PushMessage.objects.filter(pk=row.pk).update(
                attempts=attempts, next_attempt_at=now + timedelta(minutes=BACKOFF_MINUTES[attempts - 1]))
        return False
    PushMessage.objects.filter(pk=row.pk).update(status=S.SENT, attempts=row.attempts + 1)
    return True


def send_due():
    """Send what is due. Returns how many were sent."""
    now = timezone.now()
    PushMessage.objects.filter(created_at__lt=now - KEEP_FOR).delete()
    PushMessage.objects.filter(status=S.QUEUED, created_at__lt=now - GIVE_UP_AFTER).update(status=S.FAILED)
    if in_quiet_hours(now):
        return 0
    due = list(PushMessage.objects.filter(status=S.QUEUED, next_attempt_at__lte=now)
               .select_related("subscription").order_by("created_at", "pk")[:BATCH])
    if not due:
        return 0
    contact = _contact()
    return sum(send_one(row, contact) for row in due)
