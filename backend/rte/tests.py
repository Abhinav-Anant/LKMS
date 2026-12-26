import io
from datetime import date
from decimal import Decimal

import pytest
from openpyxl import load_workbook

from core.models import AuditLog
from fees.models import FeeAmount, FeeHead, Installment, Invoice
from rte.models import RteSeat
from rte.services import past_last_free_class

pytestmark = pytest.mark.django_db


@pytest.fixture
def fees(school):
    FeeAmount.objects.all().delete()  # the seeded placeholder amounts
    session = school["session"]
    class1 = school["section"].school_class
    tuition = FeeHead.objects.create(code="t-tuition", name="Tuition")
    admission = FeeHead.objects.create(code="t-admission", name="Admission", new_students_only=True)
    installments = [Installment.objects.create(session=session, name=f"T{n}", due_date=date(2026, 4, n), order=n)
                    for n in (1, 2)]
    for installment in installments:
        FeeAmount.objects.create(installment=installment, school_class=class1, fee_head=tuition, amount=Decimal("5000"))
    FeeAmount.objects.create(installment=installments[0], school_class=class1, fee_head=admission, amount=Decimal("2000"))
    return installments


def open_seat(client, student, school, **extra):
    return client.post("/api/v1/rte/seats/", {
        "student": student.pk, "entry_session": school["session"].pk, "entry_class": school["section"].school_class_id,
        "application_reference": "RTE-123", **extra,
    }, format="json")


def test_seat_marks_the_child_and_no_invoice_is_raised(school, client_for, fees):
    riya, kabir = school["students"]
    assert open_seat(client_for("office"), riya, school).status_code == 403
    principal = client_for("principal")
    made = open_seat(principal, riya, school)
    assert made.status_code == 201, made.data
    riya.refresh_from_db()
    assert riya.is_rte
    assert open_seat(principal, riya, school).status_code == 400  # already on a seat
    # The mark cannot be set by editing the student.
    principal.patch(f"/api/v1/students/{kabir.pk}/", {"is_rte": True}, format="json")
    kabir.refresh_from_db()
    assert not kabir.is_rte

    result = principal.post("/api/v1/fees/invoices/generate/", {"installment": fees[0].pk}, format="json")
    assert result.status_code == 201, result.data
    assert result.data["created"] == 1 and result.data["skipped_rte"] == 1
    assert list(Invoice.objects.values_list("student_id", flat=True)) == [kabir.pk]
    assert AuditLog.objects.filter(action="rte.seat_opened").exists()


def test_claims_are_capped_at_the_lower_of_state_amount_and_class_fee(school, client_for, fees):
    riya = school["students"][0]
    session = school["session"]
    accountant = client_for("accountant")
    seat = open_seat(accountant, riya, school).data["id"]
    rate = accountant.put("/api/v1/rte/rate/", {"session": session.pk, "unit_cost": "12000"}, format="json")
    assert rate.status_code == 200, rate.data

    def claim(number, amount):
        return accountant.post("/api/v1/rte/claims/", {
            "seat": seat, "session": session.pk, "instalment": number, "claimed_amount": amount,
            "claimed_on": "2026-10-01"}, format="json")

    first = claim(1, "5000")
    assert first.status_code == 201, first.data
    assert claim(1, "100").status_code == 400  # same instalment twice
    assert claim(2, "5001").status_code == 400  # class fee for the year is 10000
    assert claim(2, "5000").status_code == 201

    url = f"/api/v1/rte/claims/{first.data['id']}/"
    assert accountant.patch(url, {"received_amount": "4000"}, format="json").status_code == 400  # needs the date
    paid = accountant.patch(url, {"received_amount": "4000", "received_on": "2026-11-01"}, format="json")
    assert paid.status_code == 200, paid.data
    assert accountant.delete(url).status_code == 400  # money recorded

    summary = client_for("office").get("/api/v1/rte/summary/").data
    row = summary["rows"][0]
    assert (row["class_fee"], row["entitlement"], row["claimed"], row["received"]) == ("10000.00", "10000.00", "10000.00", "4000.00")
    assert row["class_label"] == "Class 1 A" and len(row["claims"]) == 2

    export = client_for("office").get("/api/v1/rte/export/")
    sheet = load_workbook(io.BytesIO(export.content)).active
    assert sheet["B2"].value == "Riya Verma" and sheet["C2"].value == "Amit Verma"


def test_ending_a_seat_brings_fees_back_and_it_can_be_reopened(school, client_for):
    riya = school["students"][0]
    principal = client_for("principal")
    seat = open_seat(principal, riya, school).data["id"]
    ended = principal.post(f"/api/v1/rte/seats/{seat}/end/", {"reason": "Left the scheme"}, format="json")
    assert ended.status_code == 200, ended.data
    riya.refresh_from_db()
    assert not riya.is_rte
    assert open_seat(principal, riya, school).status_code == 201
    assert RteSeat.objects.count() == 1
    riya.refresh_from_db()
    assert riya.is_rte


def test_teacher_cannot_see_rte_records(school, client_for):
    assert client_for("teacher").get("/api/v1/rte/summary/").status_code == 403


def test_free_seat_ends_after_class_8():
    class C:
        def __init__(self, name):
            self.name = name

    assert not past_last_free_class(C("Class 8")) and past_last_free_class(C("Class 9"))
    assert not past_last_free_class(C("Nursery")) and not past_last_free_class(None)
