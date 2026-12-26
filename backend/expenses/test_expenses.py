from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from conftest import pdf_file
from core.models import AuditLog
from expenses.models import Expense, ExpenseCategory
from fees.models import Installment, Invoice, Payment

pytestmark = pytest.mark.django_db

ENTRIES = "/api/v1/expenses/entries/"
CATEGORIES = "/api/v1/expenses/categories/"
SUMMARY = "/api/v1/expenses/summary/"


@pytest.fixture
def accountant(client_for):
    return client_for("accountant")


@pytest.fixture
def principal(client_for):
    return client_for("principal")


def category(name="Rent"):
    return ExpenseCategory.objects.get_or_create(name=name)[0]


def data(**extra):
    return {
        "spent_on": "2026-05-10", "category": category().pk, "amount": "1500.00", "mode": "cash",
        "paid_to": "Sharma Stationers", "description": "Chalk and registers", **extra,
    }


def add(client, **extra):
    response = client.post(ENTRIES, data(**extra), format="multipart")
    assert response.status_code == 201, response.data
    return response.data


def test_starter_categories_come_with_the_install():
    assert ExpenseCategory.objects.filter(name="Salaries", is_active=True).exists()


def test_recording_gives_a_voucher_number_per_financial_year(accountant):
    march = add(accountant, spent_on="2026-03-31")
    april = add(accountant, spent_on="2026-04-01")
    again = add(accountant, spent_on="2026-05-01")
    assert march["voucher_number"] == "EXP-2025-26-00001"
    assert april["voucher_number"] == "EXP-2026-27-00001"
    assert again["voucher_number"] == "EXP-2026-27-00002"
    assert AuditLog.objects.filter(action="expenses.recorded").count() == 3


@pytest.mark.parametrize("extra, field", [
    ({"amount": "0"}, "amount"),
    ({"amount": "-5"}, "amount"),
    ({"spent_on": (date.today() + timedelta(days=3)).isoformat()}, "spent_on"),
    ({"mode": "cheque"}, "reference"),
    ({"mode": "bank_transfer"}, "reference"),
    ({"paid_to": ""}, "paid_to"),
])
def test_bad_entries_are_refused(accountant, extra, field):
    response = accountant.post(ENTRIES, data(**extra), format="multipart")
    assert response.status_code == 400
    assert field in response.data
    assert not Expense.objects.exists()


def test_retired_category_takes_no_new_entries(accountant):
    old = category("Old head")
    old.is_active = False
    old.save()
    response = accountant.post(ENTRIES, data(category=old.pk), format="multipart")
    assert response.status_code == 400
    assert "category" in response.data


def test_bill_is_stored_privately_and_viewing_is_logged(accountant):
    entry = add(accountant, bill=pdf_file("bill.pdf"))
    assert entry["has_bill"] is True
    assert "bill" not in entry
    response = accountant.get(f"{ENTRIES}{entry['id']}/bill/")
    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    assert b"".join(response.streaming_content).startswith(b"%PDF-")
    assert AuditLog.objects.filter(action="expenses.bill_viewed").exists()


def test_bill_must_really_be_a_pdf_or_image(accountant):
    from django.core.files.uploadedfile import SimpleUploadedFile

    fake = SimpleUploadedFile("bill.pdf", b"<html>hello</html>", content_type="application/pdf")
    response = accountant.post(ENTRIES, data(bill=fake), format="multipart")
    assert response.status_code == 400
    assert "bill" in response.data


def test_entry_without_bill_has_none(accountant):
    entry = add(accountant)
    assert entry["has_bill"] is False
    assert accountant.get(f"{ENTRIES}{entry['id']}/bill/").status_code == 404


def test_entries_cannot_be_edited_or_deleted(principal):
    entry = add(principal)
    assert principal.patch(f"{ENTRIES}{entry['id']}/", {"amount": "1"}, format="json").status_code == 405
    assert principal.delete(f"{ENTRIES}{entry['id']}/").status_code == 405


def test_principal_cancels_with_a_reason_once(principal, accountant):
    entry = add(accountant)
    url = f"{ENTRIES}{entry['id']}/cancel/"
    assert accountant.post(url, {"reason": "Entered twice"}, format="json").status_code == 403
    assert principal.post(url, {}, format="json").status_code == 400
    response = principal.post(url, {"reason": "Entered twice"}, format="json")
    assert response.status_code == 200, response.data
    assert response.data["status"] == "cancelled"
    assert response.data["cancel_reason"] == "Entered twice"
    assert principal.post(url, {"reason": "Again"}, format="json").status_code == 400
    assert AuditLog.objects.filter(action="expenses.cancelled").count() == 1


@pytest.mark.parametrize("role", ["office", "teacher", "parent"])
def test_other_roles_see_nothing(client_for, role):
    client = client_for(role)
    for url in (ENTRIES, CATEGORIES, SUMMARY, f"{ENTRIES}export/"):
        assert client.get(url).status_code == 403, url
    assert client.post(ENTRIES, data(), format="multipart").status_code == 403


def test_categories_are_added_and_retired_but_not_deleted(accountant):
    response = accountant.post(CATEGORIES, {"name": "Lab supplies"}, format="json")
    assert response.status_code == 201, response.data
    pk = response.data["id"]
    assert accountant.post(CATEGORIES, {"name": "lab SUPPLIES"}, format="json").status_code == 400
    response = accountant.patch(f"{CATEGORIES}{pk}/", {"is_active": False}, format="json")
    assert response.data["is_active"] is False
    assert accountant.delete(f"{CATEGORIES}{pk}/").status_code == 405


def test_list_filters_by_date_category_and_search(accountant):
    add(accountant, spent_on="2026-04-05", paid_to="Jaipur Electric", category=category("Power").pk)
    add(accountant, spent_on="2026-06-05")
    assert accountant.get(ENTRIES, {"spent_on__gte": "2026-05-01"}).data["count"] == 1
    assert accountant.get(ENTRIES, {"category": category("Power").pk}).data["count"] == 1
    assert accountant.get(ENTRIES, {"search": "electric"}).data["count"] == 1


def pay(invoice, amount, paid_on, number, **extra):
    return Payment.objects.create(
        receipt_number=number, invoice=invoice, amount=Decimal(amount), mode="cash", paid_on=paid_on, **extra
    )


def test_summary_sets_fees_received_against_money_spent(accountant, principal, school):
    session = school["session"]
    invoice = Invoice.objects.create(
        number="INV-1", student=school["students"][0], session=session,
        installment=Installment.objects.filter(session=session).first(),
        school_class=school["section"].school_class, due_date=date(2026, 4, 10), gross_amount=Decimal("9000"),
    )
    pay(invoice, "5000", date(2026, 5, 2), "R1")
    pay(invoice, "700", date(2026, 5, 3), "R2", status=Payment.Status.REVERSED)
    pay(invoice, "900", date(2026, 6, 1), "R3")
    add(accountant, amount="1500.00")
    add(accountant, amount="200.50", category=category("Power").pk, mode="upi")
    add(accountant, amount="999", spent_on="2026-06-10")
    wrong = add(accountant, amount="4000")
    principal.post(f"{ENTRIES}{wrong['id']}/cancel/", {"reason": "Wrong"}, format="json")

    response = accountant.get(SUMMARY, {"from": "2026-05-01", "to": "2026-05-31"})

    assert response.status_code == 200
    assert Decimal(response.data["fees_received"]) == Decimal("5000")
    assert Decimal(response.data["spent"]) == Decimal("1700.50")
    assert Decimal(response.data["difference"]) == Decimal("3299.50")
    assert [(r["label"], Decimal(r["total"])) for r in response.data["by_category"]] == [
        ("Rent", Decimal("1500")), ("Power", Decimal("200.50"))
    ]
    assert {r["mode"]: Decimal(r["total"]) for r in response.data["by_mode"]} == {
        "cash": Decimal("1500"), "upi": Decimal("200.50")
    }


def test_summary_defaults_to_this_month(accountant):
    response = accountant.get(SUMMARY)
    assert response.data["from"] == timezone.localdate().replace(day=1)
    assert response.data["to"] == timezone.localdate()


@pytest.mark.parametrize("params", [{"from": "2026-13-01"}, {"from": "soon"}, {"from": "2026-06-01", "to": "2026-05-01"}])
def test_summary_refuses_bad_dates(accountant, params):
    assert accountant.get(SUMMARY, params).status_code == 400


def test_export_is_a_csv_that_spreadsheets_cannot_execute(accountant):
    add(accountant, paid_to="=HYPERLINK(1)", spent_on="2026-05-10")
    add(accountant, paid_to="Outside", spent_on="2026-07-10")
    response = accountant.get(f"{ENTRIES}export/", {"spent_on__lte": "2026-05-31"})
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/csv")
    text = response.content.decode("utf-8-sig")
    assert "EXP-2026-27-00001" in text
    assert "'=HYPERLINK(1)" in text
    assert "Outside" not in text
