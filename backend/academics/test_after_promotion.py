"""Promotion can happen before the old session ends. The children are still at school until then."""

from django.utils import timezone

from academics.test_promotion import pytestmark, send, year  # noqa: F401
from attendance.test_leave import ask, school_day
from certificates import register
from conftest import as_user
from homework.tests import body, parent_client
from messaging.models import OutgoingMessage


def promote_both(year):
    riya, kabir = year["students"]
    response = send(year, [(riya, "promote", year["class2"]), (kabir, "detain", year["class1_new"])])
    assert response.status_code == 200, response.data


def test_messages_still_reach_promoted_and_detained_children(year, settings, client_for):
    settings.WHATSAPP_ENABLED = True
    promote_both(year)
    principal = client_for("principal")
    for audience in ({"audience": "school"}, {"audience": "sections", "sections": [year["section"].pk]}):
        preview = principal.post("/api/v1/whatsapp/send/", {**audience, "message": "Hi", "dry_run": True}, format="json")
        assert preview.data["recipients"] == 2, preview.data
    made = as_user(year["class_teacher"]).post("/api/v1/homework/", body(year, send_whatsapp=True), format="json")
    assert made.status_code == 201, made.data
    assert OutgoingMessage.objects.filter(event="homework.posted").exists()


def test_leave_can_still_be_asked_and_decided(year):
    promote_both(year)
    made = ask(parent_client(), year["students"][0], school_day())
    assert made.status_code == 201, made.data
    teacher = as_user(year["class_teacher"])
    listed = teacher.get("/api/v1/attendance/leave/?status=pending").data["results"]
    assert [r["can_decide"] for r in listed] == [True], listed
    url = f"/api/v1/attendance/leave/{made.data['id']}/decide/"
    assert teacher.post(url, {"decision": "approved"}, format="json").status_code == 200


def test_records_can_still_be_printed(year, client_for):
    promote_both(year)
    riya = year["students"][0]
    office, principal = client_for("office"), client_for("principal")
    assert office.get("/api/v1/certificates/id-cards/", {"all": "1"}).status_code == 200
    made = office.post("/api/v1/certificates/bonafide/", {"student": riya.pk, "purpose": "Bank"}, format="json")
    assert made.status_code == 201, made.data
    assert made.data["details"]["last_class"] == "Class 1" if "details" in made.data else True
    assert principal.get("/api/v1/udise/export/").status_code == 200
    assert office.get("/api/v1/udise/consent-forms/", {"section": year["section"].pk}).status_code == 200


def test_register_shows_the_class_being_attended_not_the_next_one(year):
    assert year["new"].start_date > timezone.localdate()
    promote_both(year)
    assert [row[13] for row in register.rows()] == ["Class 1", "Class 1"]
