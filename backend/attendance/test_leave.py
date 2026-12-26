from datetime import timedelta

import pytest
from django.utils import timezone

from attendance.models import AttendanceRecord, LeaveRequest
from conftest import as_user
from homework.tests import parent_client
from messaging.models import OutgoingMessage
from schoolcalendar.models import CalendarEntry

pytestmark = pytest.mark.django_db


def school_day():
    today = timezone.localdate()
    return today if today.weekday() != 6 else today - timedelta(days=1)


def ask(client, child, start, end=None, reason="Fever"):
    return client.post(f"/api/v1/parent/children/{child.pk}/leave/", {
        "start_date": start.isoformat(), "end_date": (end or start).isoformat(), "reason": reason,
    }, format="json")


def test_parent_asks_and_class_teacher_approves(school, settings):
    settings.WHATSAPP_ENABLED = True
    child, day = school["students"][0], school_day()
    AttendanceRecord.objects.create(student=child, section=school["section"], date=day, status="absent")
    parent = parent_client()
    made = ask(parent, child, day)
    assert made.status_code == 201, made.data
    assert ask(parent, child, day).status_code == 400  # already asked

    teacher = as_user(school["class_teacher"])
    listed = teacher.get("/api/v1/attendance/leave/?status=pending").data["results"]
    assert [r["student_name"] for r in listed] == ["Riya Verma"] and listed[0]["can_decide"]
    done = teacher.post(f"/api/v1/attendance/leave/{made.data['id']}/decide/", {"decision": "approved"}, format="json")
    assert done.status_code == 200, done.data
    assert AttendanceRecord.objects.get(student=child, date=day).status == "leave"
    assert "approved" in OutgoingMessage.objects.get(event="leave.decided").text
    rows = teacher.get(f"/api/v1/attendance/sheet/?section={school['section'].pk}&date={day}").data["rows"]
    assert [r["on_approved_leave"] for r in rows] == [True, False]
    again = teacher.post(f"/api/v1/attendance/leave/{made.data['id']}/decide/", {"decision": "rejected"}, format="json")
    assert again.status_code == 400


def test_only_the_class_teacher_or_principal_decides(school, client_for):
    made = ask(parent_client(), school["students"][0], school_day())
    url = f"/api/v1/attendance/leave/{made.data['id']}/decide/"
    # A subject teacher does not even see it; the office sees it but cannot decide.
    assert as_user(school["maths_teacher"]).post(url, {"decision": "approved"}, format="json").status_code == 404
    assert client_for("office").post(url, {"decision": "approved"}, format="json").status_code == 403
    assert client_for("principal").post(url, {"decision": "rejected"}, format="json").status_code == 200


def test_leave_dates_are_checked(school):
    parent, child, day = parent_client(), school["students"][0], school_day()
    assert ask(parent, child, day - timedelta(days=30)).status_code == 400
    assert ask(parent, child, day, day - timedelta(days=1)).status_code == 400
    CalendarEntry.objects.create(title="Closed", start_date=day, end_date=day)
    assert ask(parent, child, day).status_code == 400


def test_parent_cancels_a_pending_request_but_not_another_childs(school):
    parent, child = parent_client(), school["students"][0]
    made = ask(parent, child, school_day())
    other = school["students"][1]
    assert parent.post(f"/api/v1/parent/children/{other.pk}/leave/{made.data['id']}/cancel/").status_code == 404
    assert parent.post(f"/api/v1/parent/children/{child.pk}/leave/{made.data['id']}/cancel/").status_code == 200
    assert LeaveRequest.objects.get().status == "cancelled"
