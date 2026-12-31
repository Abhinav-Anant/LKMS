from datetime import datetime, timedelta

import pytest
from django.utils import timezone

from conftest import as_user, make_user, pdf_file
from core.models import SchoolProfile
from homework import notifications
from homework.models import Homework, HomeworkRecord
from messaging.models import OutgoingMessage
from push.models import PushMessage, PushSubscription
from users.parent_login import parent_user

pytestmark = pytest.mark.django_db
PHONE = "9829011111"


@pytest.fixture
def family(school):
    user = parent_user(PHONE)
    PushSubscription.objects.create(user=user, endpoint="https://fcm.googleapis.com/x", p256dh="B" * 87, auth="a" * 22)
    return as_user(user)


def post(school, client=None, **extra):
    client = client or as_user(school["class_teacher"])
    made = client.post("/api/v1/homework/", {"section": school["section"].pk, "title": "Read page 4", **extra},
                       format="json")
    assert made.status_code == 201, made.data
    return made.data


def diary_url(school, child=0, tail=""):
    return f"/api/v1/parent/children/{school['students'][child].pk}/homework/{tail}"


def test_every_post_reaches_the_app_and_opens_the_homework(school, family, settings):
    made = post(school)
    messages = list(PushMessage.objects.order_by("pk"))
    assert len(messages) == 2 and not OutgoingMessage.objects.exists()
    assert messages[0].url.endswith(f"?tab=homework&post={made['id']}")
    assert "Read page 4" in messages[0].body


def test_ticking_whatsapp_does_not_notify_the_app_twice(school, family, settings):
    settings.WHATSAPP_ENABLED = True
    post(school, send_whatsapp=True)
    assert OutgoingMessage.objects.count() == 2
    assert PushMessage.objects.count() == 2


def test_evening_summary_holds_posts_and_sends_one_per_child(school, family, monkeypatch):
    SchoolProfile.objects.filter(pk=SchoolProfile.get().pk).update(homework_evening_summary=True)
    evening = False
    monkeypatch.setattr(notifications, "_summary_hour_passed", lambda: evening)
    post(school)
    post(school, title="Sums 1 to 5")
    assert notifications.send_evening_summary() == 0 and not PushMessage.objects.exists()
    evening = True
    assert notifications.send_evening_summary() == 2
    assert PushMessage.objects.count() == 2
    assert "Read page 4" in PushMessage.objects.first().body and "Sums 1 to 5" in PushMessage.objects.first().body
    assert notifications.send_evening_summary() == 0
    post(school, title="Late one")  # after the hour it goes straight away
    assert PushMessage.objects.count() == 4


def test_marking_shows_to_that_child_only_and_alerts_once(school, family):
    made = post(school)
    PushMessage.objects.all().delete()
    teacher = as_user(school["class_teacher"])
    riya, kabir = (s.pk for s in school["students"])
    url = f"/api/v1/homework/{made['id']}/register/"
    body = {"students": [{"student": riya, "status": "done"},
                         {"student": kabir, "status": "not_done", "comment": "Notebook not brought"}]}
    saved = teacher.put(url, body, format="json")
    assert saved.status_code == 200, saved.data
    assert [c["status"] for c in saved.data["students"]] == ["done", "not_done"]
    teacher.put(url, body, format="json")
    assert PushMessage.objects.count() == 1 and "Notebook not brought" in PushMessage.objects.get().body
    theirs = family.get(diary_url(school, 1)).data
    assert theirs["results"][0]["status"] == "not_done" and theirs["summary"]["not_done"] == 1
    assert family.get(diary_url(school, 0)).data["results"][0]["comment"] == ""
    listed = teacher.get("/api/v1/homework/").data["results"][0]
    assert (listed["done_count"], listed["not_done_count"]) == (1, 1)


def test_who_may_mark(school, client_for):
    made = post(school)
    url = f"/api/v1/homework/{made['id']}/register/"
    body = {"students": [{"student": school["students"][0].pk, "status": "done"}]}
    assert as_user(school["maths_teacher"]).put(url, body, format="json").status_code == 403
    assert client_for("office").put(url, body, format="json").status_code == 403
    assert client_for("office").get(url).status_code == 200
    assert client_for("teacher").get(url).status_code == 404
    listed = as_user(school["maths_teacher"]).get("/api/v1/homework/").data["results"][0]
    assert listed["can_mark"] is False
    stranger = {"students": [{"student": 999999, "status": "done"}]}
    assert as_user(school["class_teacher"]).put(url, stranger, format="json").status_code == 400


def test_diary_notes_take_comments_but_no_status(school):
    made = post(school, kind="diary")
    url = f"/api/v1/homework/{made['id']}/register/"
    child = school["students"][0].pk
    teacher = as_user(school["class_teacher"])
    assert teacher.put(url, {"students": [{"student": child, "status": "done"}]}, format="json").status_code == 400
    assert teacher.put(url, {"students": [{"student": child, "comment": "Well read"}]}, format="json").status_code == 200


def test_history_is_complete_and_searchable(school, family):
    start = school["session"].start_date
    old = Homework.objects.create(section=school["section"], title="First week sums", date=start)
    Homework.objects.create(section=school["section"], title="Today", date=timezone.localdate())
    every = family.get(diary_url(school)).data
    assert every["count"] == 2 and every["has_more"] is False
    assert [h["id"] for h in family.get(diary_url(school), {"month": start.strftime("%Y-%m"), "search": "sums"}).data["results"]] == [old.pk]
    assert family.get(diary_url(school), {"post": old.pk}).data["count"] == 1
    assert family.get(diary_url(school), {"month": "junk"}).status_code == 400


def test_seen_and_questions_and_replies(school, family):
    made = post(school)
    teacher = as_user(school["class_teacher"])
    PushMessage.objects.all().delete()
    assert family.post(diary_url(school, tail="seen/"), {"ids": [made["id"], 999999]}, format="json").status_code == 204
    assert teacher.get("/api/v1/homework/").data["results"][0]["seen_count"] == 1
    ask = diary_url(school, tail=f"{made['id']}/message/")
    assert family.post(ask, {"text": "Which page?"}, format="json").status_code == 204
    assert teacher.get("/api/v1/homework/questions/").data[0]["count"] == 1
    reply = f"/api/v1/homework/{made['id']}/reply/"
    child = school["students"][0].pk
    assert teacher.post(reply, {"student": child, "text": "Page 4"}, format="json").status_code == 201
    assert teacher.get("/api/v1/homework/questions/").data == []
    assert "Page 4" in PushMessage.objects.get().body
    thread = family.get(diary_url(school)).data["results"][0]["messages"]
    assert [(m["from_parent"], m["text"]) for m in thread] == [(True, "Which page?"), (False, "Page 4")]
    for n in range(9):
        family.post(ask, {"text": "again"}, format="json")
    assert family.post(ask, {"text": "again"}, format="json").status_code == 429


def test_another_family_sees_nothing(school):
    made = post(school)
    stranger = as_user(make_user("parent", "other"))
    stranger_user = make_user("parent", "other2")
    stranger_user.phone = "9000000000"
    stranger_user.save()
    for client in (stranger, as_user(stranger_user)):
        assert client.get(diary_url(school)).status_code in (403, 404)
        assert client.post(diary_url(school, tail=f"{made['id']}/message/"), {"text": "hi"}, format="json").status_code in (403, 404)


def test_attachments(school, family, django_capture_on_commit_callbacks):
    made = post(school)
    teacher = as_user(school["class_teacher"])
    url = f"/api/v1/homework/{made['id']}/attachments/"
    added = teacher.post(url, {"file": pdf_file("Worksheet.pdf")}, format="multipart")
    assert added.status_code == 201, added.data
    attachment = added.data["attachments"][0]
    assert attachment["name"] == "Worksheet.pdf"
    got = family.get(diary_url(school, tail=f"{made['id']}/attachments/{attachment['id']}/"))
    assert got.status_code == 200 and b"".join(got.streaming_content).startswith(b"%PDF")
    from django.core.files.uploadedfile import SimpleUploadedFile
    bad = SimpleUploadedFile("x.pdf", b"<html>", content_type="application/pdf")
    assert teacher.post(url, {"file": bad}, format="multipart").status_code == 400
    assert as_user(school["maths_teacher"]).post(url, {"file": pdf_file()}, format="multipart").status_code == 403
    with django_capture_on_commit_callbacks(execute=True):
        assert teacher.delete(f"{url}{attachment['id']}/").status_code == 204


def test_a_marked_post_is_kept_unless_the_principal_deletes_it(school, client_for):
    made = post(school)
    HomeworkRecord.objects.create(homework_id=made["id"], student=school["students"][0], status="done")
    assert as_user(school["class_teacher"]).delete(f"/api/v1/homework/{made['id']}/").status_code == 403
    assert client_for("principal").delete(f"/api/v1/homework/{made['id']}/").status_code == 204


def test_overview_for_the_principal(school, client_for):
    made = post(school)
    child = school["students"][1].pk
    as_user(school["class_teacher"]).put(f"/api/v1/homework/{made['id']}/register/",
                                         {"students": [{"student": child, "status": "not_done"}]}, format="json")
    seen = client_for("principal").get("/api/v1/homework/overview/").data
    assert seen["students"][0]["student"] == child and seen["students"][0]["not_done"] == 1
    assert next(s for s in seen["sections"] if s["id"] == school["section"].pk)["posts"] == 1
    assert any(s["posts"] == 0 for s in seen["sections"])
    assert as_user(school["class_teacher"]).get("/api/v1/homework/overview/").status_code == 403
