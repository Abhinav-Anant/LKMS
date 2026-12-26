from datetime import timedelta

import pytest
from django.utils import timezone

from academics.models import PeriodSlot, Subject, TimetableEntry
from conftest import as_user, make_user
from staffing.models import LeaveRequest, LeaveType, StaffAttendance, StaffMember, Substitution

pytestmark = pytest.mark.django_db

API = "/api/v1/staff"


def working_day(start, step=1):
    day = start
    while day.weekday() == 6:
        day += timedelta(days=step)
    return day


@pytest.fixture
def today():
    return working_day(timezone.localdate(), -1)


@pytest.fixture
def next_week(school):
    """A Monday inside the current session, so leave has room to run."""
    session = school["session"]
    day = max(timezone.localdate(), session.start_date) + timedelta(days=7)
    day -= timedelta(days=day.weekday())
    if day + timedelta(days=8) > session.end_date:
        day -= timedelta(days=28)
    return day


@pytest.fixture
def office(db):
    return as_user(make_user("office"))


@pytest.fixture
def principal(db):
    return as_user(make_user("principal"))


def register(client, day):
    response = client.get(f"{API}/register/", {"date": day.isoformat()})
    assert response.status_code == 200, response.data
    return response.data


def member(user):
    return StaffMember.for_user(user)


def casual():
    return LeaveType.objects.get(name="Casual leave")


def apply(client, start, end=None, **extra):
    body = {"leave_type": casual().pk, "start_date": start.isoformat(), "end_date": (end or start).isoformat(),
            "reason": "Family function", **extra}
    return client.post(f"{API}/leave/", body, format="json")


def test_register_lists_staff_logins_and_helpers_but_not_parents(school, office, today):
    make_user("parent", "p1")
    added = office.post(f"{API}/members/", {"name": "Ramu Lal", "job_title": "Peon"}, format="json")
    assert added.status_code == 201, added.data
    names = [r["name"] for r in register(office, today)["rows"]]
    assert "Ramu Lal" in names and "ct" in names and "p1" not in names


def test_office_marks_and_corrects_the_register(school, office, today):
    row = member(school["class_teacher"])
    body = {"date": today.isoformat(), "records": [{"staff": row.pk, "status": "present"}]}
    assert office.post(f"{API}/register/", body, format="json").status_code == 200
    body["records"][0]["status"] = "absent"
    assert office.post(f"{API}/register/", body, format="json").status_code == 200
    assert StaffAttendance.objects.get().status == "absent"


def test_register_refuses_teachers_future_dates_and_sundays(school, office, today):
    assert as_user(school["class_teacher"]).get(f"{API}/register/", {"date": today.isoformat()}).status_code == 403
    row = member(school["class_teacher"])
    tomorrow = working_day(timezone.localdate() + timedelta(days=1))
    sunday = timezone.localdate() - timedelta(days=(timezone.localdate().weekday() + 1) % 7 or 7)
    for bad in (tomorrow, sunday):
        body = {"date": bad.isoformat(), "records": [{"staff": row.pk, "status": "present"}]}
        assert office.post(f"{API}/register/", body, format="json").status_code == 400


def test_month_summary_counts_half_days(school, office, today):
    row = member(school["class_teacher"])
    office.post(f"{API}/register/", {"date": today.isoformat(), "records": [{"staff": row.pk, "status": "half_day"}]}, format="json")
    rows = office.get(f"{API}/month/", {"month": today.strftime("%Y-%m")}).data
    mine = next(r for r in rows if r["staff"] == row.pk)
    assert mine["half_day"] == 1 and mine["days_worked"] == 0.5


def test_teacher_applies_and_principal_approves(school, principal, next_week):
    teacher = as_user(school["class_teacher"])
    # Saturday to Monday skips the Sunday.
    saturday = next_week + timedelta(days=5)
    response = apply(teacher, saturday, saturday + timedelta(days=2))
    assert response.status_code == 201, response.data
    assert response.data["days"] == 2 and response.data["status"] == "pending"
    decided = principal.post(f"{API}/leave/{response.data['id']}/decide/", {"approve": True}, format="json")
    assert decided.status_code == 200 and decided.data["status"] == "approved"
    balance = next(b for b in teacher.get(f"{API}/leave/balances/").data if b["name"] == "Casual leave")
    assert balance["allowed"] == 12 and balance["used"] == 2 and balance["remaining"] == 10


def test_leave_rules(school, principal, office, next_week):
    teacher = as_user(school["class_teacher"])
    sunday = next_week + timedelta(days=6)
    assert apply(teacher, sunday).status_code == 400
    assert apply(teacher, next_week, next_week - timedelta(days=1)).status_code == 400
    assert apply(teacher, next_week, next_week + timedelta(days=1), half_day=True).status_code == 400
    first = apply(teacher, next_week, half_day=True)
    assert first.status_code == 201 and first.data["days"] == 0.5
    assert apply(teacher, next_week).status_code == 400  # overlaps
    url = f"{API}/leave/{first.data['id']}/decide/"
    assert teacher.post(url, {"approve": True}, format="json").status_code == 403
    assert office.post(url, {"approve": True}, format="json").status_code == 403
    assert principal.post(url, {"approve": False, "note": "Exams"}, format="json").data["status"] == "rejected"
    assert principal.post(url, {"approve": True}, format="json").status_code == 400  # already decided


def test_staff_see_and_cancel_only_their_own_leave(school, next_week):
    mine = as_user(school["class_teacher"])
    other = as_user(school["maths_teacher"])
    leave = apply(mine, next_week).data
    assert other.get(f"{API}/leave/").data == []
    assert other.post(f"{API}/leave/{leave['id']}/cancel/").status_code == 404
    assert apply(other, next_week + timedelta(days=1), staff=member(school["class_teacher"]).pk).status_code == 403
    assert mine.post(f"{API}/leave/{leave['id']}/cancel/").data["status"] == "cancelled"


def test_principal_cannot_approve_own_leave(school, principal, next_week):
    leave = apply(principal, next_week).data
    assert principal.post(f"{API}/leave/{leave['id']}/decide/", {"approve": True}, format="json").status_code == 403


def test_approved_leave_shows_in_the_register(school, office, principal, today):
    teacher = school["class_teacher"]
    StaffAttendance.objects.create(staff=member(teacher), date=today, status="absent")
    leave = apply(as_user(teacher), today).data
    principal.post(f"{API}/leave/{leave['id']}/decide/", {"approve": True}, format="json")
    row = next(r for r in register(office, today)["rows"] if r["staff"] == member(teacher).pk)
    assert row["status"] == "leave" and row["leave"] == "Casual leave"


@pytest.fixture
def timetable(school, today):
    period = PeriodSlot.objects.get(number=1)
    TimetableEntry.objects.create(
        section=school["section"], weekday=today.isoweekday(), period=period,
        subject=Subject.objects.get(name="Mathematics"), teacher=school["class_teacher"],
    )
    return period


def test_substitute_for_an_absent_teacher(school, office, today, timetable):
    absent, cover = member(school["class_teacher"]), member(school["maths_teacher"])
    assert office.get(f"{API}/substitutes/", {"date": today.isoformat()}).data["rows"] == []
    StaffAttendance.objects.create(staff=absent, date=today, status="absent")
    rows = office.get(f"{API}/substitutes/", {"date": today.isoformat()}).data["rows"]
    assert len(rows) == 1 and cover.pk in [f["id"] for f in rows[0]["free"]] and absent.pk not in [f["id"] for f in rows[0]["free"]]

    body = {"date": today.isoformat(), "section": school["section"].pk, "period": timetable.pk, "substitute": cover.pk}
    assert office.post(f"{API}/substitutes/", body, format="json").status_code == 200
    assert Substitution.objects.get().substitute == cover
    covers = as_user(school["maths_teacher"]).get(f"{API}/my-covers/", {"date": today.isoformat()}).data
    assert covers[0]["section"] == school["section"].pk and covers[0]["takes_attendance"]

    body["substitute"] = None
    assert office.post(f"{API}/substitutes/", body, format="json").status_code == 200
    assert not Substitution.objects.exists()


def test_a_busy_or_absent_teacher_cannot_be_the_substitute(school, office, today, timetable):
    absent = member(school["class_teacher"])
    StaffAttendance.objects.create(staff=absent, date=today, status="absent")
    body = {"date": today.isoformat(), "section": school["section"].pk, "period": timetable.pk, "substitute": absent.pk}
    assert office.post(f"{API}/substitutes/", body, format="json").status_code == 400


def test_substitute_takes_the_absent_class_teachers_register(school, today, timetable):
    teacher = make_user("teacher", "sub")
    client = as_user(teacher)
    query = {"section": school["section"].pk, "date": today.isoformat()}
    assert client.get("/api/v1/attendance/sheet/", query).status_code == 403
    StaffAttendance.objects.create(staff=member(school["class_teacher"]), date=today, status="absent")
    Substitution.objects.create(date=today, section=school["section"], period=timetable,
                                subject=Subject.objects.get(name="Mathematics"),
                                absent=member(school["class_teacher"]), substitute=member(teacher))
    assert client.get("/api/v1/attendance/sheet/", query).data["can_edit"]
    body = {**query, "records": [{"student": s.pk, "status": "present"} for s in school["students"]]}
    assert client.post("/api/v1/attendance/sheet/", body, format="json").status_code == 200


def test_cancelling_leave_after_cover_removes_the_substitute(school, office, principal, today, timetable):
    teacher = school["class_teacher"]
    leave = apply(as_user(teacher), today).data
    principal.post(f"{API}/leave/{leave['id']}/decide/", {"approve": True}, format="json")
    body = {"date": today.isoformat(), "section": school["section"].pk, "period": timetable.pk,
            "substitute": member(school["maths_teacher"]).pk}
    assert office.post(f"{API}/substitutes/", body, format="json").status_code == 200
    assert principal.post(f"{API}/leave/{leave['id']}/cancel/").status_code == 200
    assert not Substitution.objects.exists()
    assert LeaveRequest.objects.get().status == "cancelled"


def test_school_holidays_are_not_leave_or_register_days(school, office, next_week, today):
    from schoolcalendar.models import CalendarEntry

    CalendarEntry.objects.create(title="Diwali", kind="holiday", start_date=next_week, end_date=next_week)
    CalendarEntry.objects.create(title="Summer break", kind="holiday", start_date=next_week + timedelta(days=1),
                                 end_date=next_week + timedelta(days=1), students_only=True)
    teacher = as_user(school["class_teacher"])
    response = apply(teacher, next_week, next_week + timedelta(days=2))
    assert response.status_code == 201 and response.data["days"] == 2  # staff still work on a students-only holiday

    CalendarEntry.objects.create(title="Local holiday", kind="holiday", start_date=today, end_date=today)
    body = {"date": today.isoformat(), "records": [{"staff": member(school["class_teacher"]).pk, "status": "present"}]}
    assert office.post(f"{API}/register/", body, format="json").status_code == 400


def test_approving_the_substitutes_own_leave_frees_the_period(school, office, principal, today, timetable):
    StaffAttendance.objects.create(staff=member(school["class_teacher"]), date=today, status="absent")
    body = {"date": today.isoformat(), "section": school["section"].pk, "period": timetable.pk,
            "substitute": member(school["maths_teacher"]).pk}
    assert office.post(f"{API}/substitutes/", body, format="json").status_code == 200
    leave = apply(as_user(school["maths_teacher"]), today).data
    principal.post(f"{API}/leave/{leave['id']}/decide/", {"approve": True}, format="json")
    assert not Substitution.objects.exists()
