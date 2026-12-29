"""Messages staff write themselves: to one child's parent, to classes or sections, or to the whole school.

One message goes per child, to the child's main contact, so it can name the child.
"""

import math

from django.conf import settings
from django.db.models import Max

from academics.models import Enrollment
from core import audit
from core.models import SchoolProfile
from core.notify import notify
from students.models import Student

from . import templates
from .models import OptOut, OutgoingMessage


def recipients(audience, student=None, classes=(), sections=()):
    if audience == "student":
        return [student]
    enrolled = Enrollment.objects.filter(session__is_current=True, status__in=Enrollment.IN_CLASS,
                                         student__status__in=[Student.Status.ACTIVE, Student.Status.ALUMNI])
    if audience == "classes":
        enrolled = enrolled.filter(section__school_class__in=classes)
    elif audience == "sections":
        enrolled = enrolled.filter(section__in=sections)
    return list(Student.objects.filter(pk__in=enrolled.values("student_id")))


def send(request, *, audience, message, student=None, classes=(), sections=(), dry_run=False):
    """Queue the message, or with `dry_run` only say who would get it."""
    opted_out = set(OptOut.objects.values_list("phone", flat=True))
    ready, no_phone, stopped, sample = [], 0, 0, ""
    for child in recipients(audience, student, classes, sections):
        phone = templates.student_phone(child)
        if not phone:
            no_phone += 1
            continue
        sample = sample or templates.custom_message({"student": child, "body": message})[0][1]
        if phone in opted_out:
            stopped += 1
        else:
            ready.append(child)
    result = {
        "recipients": len(ready), "queued": 0, "no_phone": no_phone, "opted_out": stopped,
        "sample": sample,
        "minutes": math.ceil(len(ready) / max(settings.WHATSAPP_RATE_PER_MINUTE, 1)),
    }
    if dry_run or not ready:
        return result
    event = "message.custom" if audience == "student" else "message.broadcast"
    last = OutgoingMessage.objects.aggregate(last=Max("pk"))["last"] or 0
    for child in ready:
        notify(event, student=child, body=message)
    result["queued"] = OutgoingMessage.objects.filter(pk__gt=last, event=event, status=OutgoingMessage.Status.QUEUED).count()
    audit.record(request, "whatsapp.message_sent", student if audience == "student" else SchoolProfile.get(),
                 audience=audience, queued=result["queued"], text=message[:200])
    return result
