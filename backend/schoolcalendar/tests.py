from datetime import date, timedelta

import pytest
from django.utils import timezone

from conftest import as_user
from schoolcalendar import services
from schoolcalendar.models import CalendarEntry

pytestmark = pytest.mark.django_db


def test_working_days_skip_sundays_and_holidays_but_not_events():
    CalendarEntry.objects.create(title="Diwali", start_date=date(2026, 11, 7), end_date=date(2026, 11, 10))
    CalendarEntry.objects.create(title="Sports day", kind="event", start_date=date(2026, 11, 11), end_date=date(2026, 11, 11))
    # 6 Nov 2026 is a Friday, 8 Nov a Sunday.
    assert services.working_days(date(2026, 11, 6), date(2026, 11, 11)) == [date(2026, 11, 6), date(2026, 11, 11)]
    assert not services.is_working_day(date(2026, 11, 9))
    assert services.holiday_on(date(2026, 11, 9)).title == "Diwali"
    assert not services.is_working_day(date(2026, 11, 15))


def test_students_only_holiday_is_a_working_day_for_staff():
    CalendarEntry.objects.create(title="Staff training", start_date=date(2026, 11, 2), end_date=date(2026, 11, 2),
                                 students_only=True)
    assert not services.is_working_day(date(2026, 11, 2))
    assert services.is_working_day(date(2026, 11, 2), staff=True)


def test_office_manages_the_calendar_and_teachers_only_read(client_for):
    office, teacher = client_for("office"), client_for("teacher")
    body = {"title": "Holi", "start_date": "2027-03-22"}
    assert teacher.post("/api/v1/calendar/", body, format="json").status_code == 403
    made = office.post("/api/v1/calendar/", body, format="json")
    assert made.status_code == 201, made.data
    assert made.data["end_date"] == "2027-03-22"
    assert [e["title"] for e in teacher.get("/api/v1/calendar/?from=2027-03-01&to=2027-03-31").data] == ["Holi"]
    assert teacher.get("/api/v1/calendar/?from=2027-04-01").data == []
    assert teacher.get("/api/v1/calendar/?from=2027-02-30").status_code == 400
    bad = {"title": "x", "start_date": "2027-03-22", "end_date": "2027-03-21"}
    assert office.post("/api/v1/calendar/", bad, format="json").status_code == 400


def test_attendance_cannot_be_marked_on_a_holiday(school):
    today = timezone.localdate()
    day = today if today.weekday() != 6 else today - timedelta(days=1)
    CalendarEntry.objects.create(title="Local holiday", start_date=day, end_date=day)
    client = as_user(school["class_teacher"])
    response = client.post("/api/v1/attendance/sheet/", {
        "section": school["section"].pk, "date": day.isoformat(),
        "records": [{"student": school["students"][0].pk, "status": "present"}],
    }, format="json")
    assert response.status_code == 400 and "holiday" in str(response.data)
