from datetime import timedelta

import pytest
from django.utils import timezone

from academics.models import AcademicSession, Enrollment, SchoolClass, Section
from conftest import as_user, make_user
from students.models import Student

pytestmark = pytest.mark.django_db
URL = "/api/v1/academics/promotion/"
E = Enrollment.Status


@pytest.fixture
def year(school, seeded, client_for):
    new = seeded["open_session"]
    return {**school, "new": new, "principal": client_for("principal"),
            "class2": Section.objects.get(session=new, school_class__code="2", name="A"),
            "class1_new": Section.objects.get(session=new, school_class__code="1", name="A")}


def send(year, decisions, client=None, **extra):
    rows = [{"student": s.pk, "decision": d, "section": sec.pk if sec else None} for s, d, sec in decisions]
    return (client or year["principal"]).post(
        URL, {"section": year["section"].pk, "to_session": year["new"].pk, "rows": rows, **extra}, format="json")


def undo(year, student):
    return year["principal"].post(
        URL + "undo/", {"section": year["section"].pk, "to_session": year["new"].pk, "student": student.pk}, format="json")


def final_class(year):
    """Move the fixture's section to the highest class."""
    year["section"].school_class = SchoolClass.objects.order_by("-order").first()
    year["section"].name = "Z"
    year["section"].save()


def test_promote_one_and_detain_one(year):
    riya, kabir = year["students"]
    response = send(year, [(riya, "promote", year["class2"]), (kabir, "detain", year["class1_new"])])
    assert response.status_code == 200, response.data
    assert response.data == {"promote": 1, "detain": 1, "pass_out": 0}
    assert Enrollment.objects.get(student=riya, session=year["session"]).status == E.PROMOTED
    assert Enrollment.objects.get(student=kabir, session=year["session"]).status == E.DETAINED
    new = Enrollment.objects.get(student=riya, session=year["new"])
    assert (new.section, new.status, new.roll_number, new.enrolled_on) == (
        year["class2"], E.ACTIVE, 1, max(year["new"].start_date, timezone.localdate()))
    assert Enrollment.objects.get(student=kabir, session=year["new"]).section == year["class1_new"]

    rows = year["principal"].get(URL, {"section": year["section"].pk, "to_session": year["new"].pk}).data["students"]
    assert [(r["name"], r["new_section"], r["can_move"]) for r in rows] == [
        ("Riya Verma", "Class 2 A", False), ("Kabir Verma", "Class 1 A", False)]


def test_old_session_registers_still_list_promoted_children(year):
    riya, kabir = year["students"]
    assert send(year, [(riya, "promote", year["class2"])]).status_code == 200
    sections = as_user(year["class_teacher"]).get("/api/v1/academics/my-sections/").data
    assert sections[0]["strength"] == 2
    from attendance.services import roster

    assert {e.student_id for e in roster(year["section"])} == {riya.pk, kabir.pk}


def test_nothing_is_saved_when_one_row_is_wrong(year):
    riya, kabir = year["students"]
    response = send(year, [(riya, "promote", year["class2"]), (kabir, "promote", year["class1_new"])])
    assert response.status_code == 400
    assert not Enrollment.objects.filter(session=year["new"]).exists()
    assert set(Enrollment.objects.values_list("status", flat=True)) == {E.ACTIVE}


def test_a_student_cannot_be_moved_twice(year):
    riya, _ = year["students"]
    assert send(year, [(riya, "promote", year["class2"])]).status_code == 200
    assert send(year, [(riya, "detain", year["class1_new"])]).status_code == 400
    assert send(year, [(riya, "promote", year["class2"]), (riya, "promote", year["class2"])]).status_code == 400


def test_capacity_is_respected(year):
    year["class2"].capacity = 1
    year["class2"].save()
    response = send(year, [(s, "promote", year["class2"]) for s in year["students"]])
    assert response.status_code == 400 and "holds 1 students" in str(response.data)


def test_roll_numbers_follow_name_order_or_stay_empty(year):
    riya, kabir = year["students"]
    assert send(year, [(s, "promote", year["class2"]) for s in year["students"]]).status_code == 200
    rolls = dict(Enrollment.objects.filter(session=year["new"]).values_list("student_id", "roll_number"))
    assert rolls == {kabir.pk: 1, riya.pk: 2}
    assert undo(year, riya).status_code == 204
    assert send(year, [(riya, "promote", year["class2"])], assign_roll_numbers=False).status_code == 200
    assert Enrollment.objects.get(student=riya, session=year["new"]).roll_number is None


def test_passing_out_waits_for_the_session_to_end(year):
    final_class(year)
    riya, _ = year["students"]
    year["session"].end_date = timezone.localdate() + timedelta(days=5)
    year["session"].save()
    assert send(year, [(riya, "pass_out", None)]).status_code == 400
    year["new"].is_current = True
    year["new"].save()
    assert send(year, [(riya, "promote", year["class2"])]).status_code == 400
    assert send(year, [(riya, "pass_out", None)]).status_code == 200
    riya.refresh_from_db()
    assert riya.status == Student.Status.ALUMNI
    assert Enrollment.objects.get(student=riya).status == E.COMPLETED
    assert undo(year, riya).status_code == 204
    riya.refresh_from_db()
    assert riya.status == Student.Status.ACTIVE


def test_only_the_highest_class_can_pass_out(year):
    assert send(year, [(year["students"][0], "pass_out", None)]).status_code == 400


def test_undo_is_refused_once_the_new_session_is_used(year):
    from attendance.models import AttendanceRecord

    riya, kabir = year["students"]
    assert undo(year, riya).status_code == 400  # not moved yet
    assert send(year, [(s, "promote", year["class2"]) for s in year["students"]]).status_code == 200
    AttendanceRecord.objects.create(student=riya, section=year["class2"], date=year["new"].start_date, status="present")
    refused = undo(year, riya)
    assert refused.status_code == 400 and "attendance" in str(refused.data)
    assert undo(year, kabir).status_code == 204
    assert Enrollment.objects.get(student=kabir).status == E.ACTIVE


def test_copy_sections_keeps_existing_ones(year):
    Section.objects.create(session=year["session"], school_class=SchoolClass.objects.get(code="1"), name="B", capacity=25)
    body = {"from_session": year["session"].pk, "to_session": year["new"].pk}
    assert year["principal"].post(URL + "copy-sections/", body, format="json").data == {"created": 1}
    assert Section.objects.get(session=year["new"], school_class__code="1", name="B").capacity == 25
    assert year["principal"].post(URL + "copy-sections/", body, format="json").data == {"created": 0}
    back = {"from_session": year["new"].pk, "to_session": year["session"].pk}
    assert year["principal"].post(URL + "copy-sections/", back, format="json").status_code == 400


def test_only_managers_can_promote(year):
    office = as_user(make_user("office", "clerk"))
    assert send(year, [(year["students"][0], "promote", year["class2"])], client=office).status_code == 403
    assert office.get(URL, {"section": year["section"].pk, "to_session": year["new"].pk}).status_code == 403


def test_tc_after_early_promotion(year):
    """Leaving after being promoted: both places are given up, and the TC names the class actually attended."""
    from certificates import services
    from certificates.models import TransferCertificate

    riya, _ = year["students"]
    assert send(year, [(riya, "promote", year["class2"])]).status_code == 200
    tc = TransferCertificate.objects.create(student=riya, application_date=timezone.localdate(),
                                            leaving_date=timezone.localdate(), reason="Moving")
    tc = services.issue(tc, year["class_teacher"])
    assert tc.details["last_class"] == "Class 1"
    assert set(Enrollment.objects.filter(student=riya).values_list("status", flat=True)) == {E.LEFT}
    services.cancel(tc, year["class_teacher"], "Stayed")
    assert set(Enrollment.objects.filter(student=riya).values_list("status", flat=True)) == {E.ACTIVE}


def test_overview_shows_the_last_exam_result(year):
    from assessments.models import Assessment, Mark
    from exams.models import ExamTerm

    session = year["session"]
    term = ExamTerm.objects.create(session=session, name="Annual", order=2, start_date=session.start_date, end_date=session.end_date)
    test = Assessment.objects.create(section=year["section"], subject=year["maths"], term=term, name="Annual",
                                     date=session.start_date, max_marks=50)
    Mark.objects.create(assessment=test, student=year["students"][0], marks=40)
    data = year["principal"].get(URL, {"section": year["section"].pk, "to_session": year["new"].pk}).data
    assert data["result_term"] == "Annual" and data["next_class"] == "Class 2"
    assert (data["students"][0]["percent"], data["students"][0]["result"]) == ("80.00", "Pass")
    assert data["students"][1]["percent"] is None
