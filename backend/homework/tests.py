import pytest
from django.utils import timezone

from academics.models import Subject
from conftest import as_user, make_user
from homework.models import Homework
from messaging.models import OutgoingMessage
from portal.tests import PHONE

pytestmark = pytest.mark.django_db


def parent_client():
    parent = make_user("parent", f"parent-{PHONE}")
    parent.phone = PHONE
    parent.save()
    return as_user(parent)


def body(school, **extra):
    return {"section": school["section"].pk, "title": "Read page 4", **extra}


def test_homework_reaches_each_parent_once_on_whatsapp_and_in_the_portal(school, settings):
    settings.WHATSAPP_ENABLED = True
    teacher = as_user(school["class_teacher"])
    made = teacher.post("/api/v1/homework/", body(school, send_whatsapp=True), format="json")
    assert made.status_code == 201, made.data
    texts = sorted(m.text for m in OutgoingMessage.objects.filter(event="homework.posted"))
    assert len(texts) == 2 and "Kabir Verma" in texts[0] and "Riya Verma" in texts[1]
    teacher.patch(f"/api/v1/homework/{made.data['id']}/", {"title": "Read page 5"}, format="json")
    assert OutgoingMessage.objects.filter(event="homework.posted").count() == 2
    seen = parent_client().get(f"/api/v1/parent/children/{school['students'][0].pk}/homework/")
    assert [h["title"] for h in seen.data["results"]] == ["Read page 5"]


def test_no_whatsapp_unless_the_teacher_asks(school, settings):
    settings.WHATSAPP_ENABLED = True
    assert as_user(school["class_teacher"]).post("/api/v1/homework/", body(school), format="json").status_code == 201
    assert not OutgoingMessage.objects.exists()


def test_subject_teacher_posts_only_their_subject_and_only_edits_their_own(school):
    maths = as_user(school["maths_teacher"])
    english = Subject.objects.get(name="English")
    assert maths.post("/api/v1/homework/", body(school), format="json").status_code == 400
    assert maths.post("/api/v1/homework/", body(school, subject=english.pk), format="json").status_code == 400
    assert maths.post("/api/v1/homework/", body(school, subject=school["maths"].pk), format="json").status_code == 201
    theirs = Homework.objects.create(section=school["section"], title="x", created_by=school["class_teacher"])
    assert maths.delete(f"/api/v1/homework/{theirs.pk}/").status_code == 403


def test_outsiders_cannot_post_or_read_and_dates_are_checked(school, client_for):
    stranger = client_for("teacher")
    assert stranger.post("/api/v1/homework/", body(school), format="json").status_code == 400
    Homework.objects.create(section=school["section"], title="x", created_by=school["class_teacher"])
    assert stranger.get("/api/v1/homework/").data["count"] == 0
    assert client_for("office").post("/api/v1/homework/", body(school), format="json").status_code == 403
    teacher = as_user(school["class_teacher"])
    tomorrow = timezone.localdate() + timezone.timedelta(days=1)
    assert teacher.post("/api/v1/homework/", body(school, date=tomorrow.isoformat()), format="json").status_code == 400
