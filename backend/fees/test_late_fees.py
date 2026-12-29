from datetime import timedelta
from decimal import Decimal

import pytest
from django.core.management import call_command
from django.utils import timezone

from core.models import SchoolProfile
from fees import late, services
from fees.models import Invoice, UpiSubmission
from fees.tests import class1, current, make_student, q1, staff, generate  # noqa: F401
from messaging.models import OutgoingMessage

pytestmark = pytest.mark.django_db


def rule(kind, amount=50, grace=0, cap=0):
    school = SchoolProfile.get()
    school.late_fee_kind, school.late_fee_amount = kind, Decimal(amount)
    school.late_fee_grace_days, school.late_fee_max = grace, Decimal(cap)
    school.save()
    return school


@pytest.fixture
def invoice(staff, current, q1, class1):  # noqa: F811
    make_student(current, class1)
    generate(staff, q1)
    return Invoice.objects.get()


def set_days_overdue(invoice, days):
    invoice.due_date = timezone.localdate() - timedelta(days=days)
    invoice.save(update_fields=["due_date"])
    return invoice


@pytest.mark.parametrize("kind,grace,cap,days,expected", [
    ("off", 0, 0, 100, "0"),
    ("once", 7, 0, 7, "0"),
    ("once", 7, 0, 8, "50"),
    ("once", 7, 0, 80, "50"),
    ("daily", 2, 0, 5, "150"),
    ("daily", 0, 120, 5, "120"),
    ("monthly", 0, 0, 1, "50"),
    ("monthly", 0, 0, 30, "50"),
    ("monthly", 0, 0, 31, "100"),
])
def test_late_fee_amount_follows_the_school_rule(seeded, kind, grace, cap, days, expected):
    school = rule(kind, grace=grace, cap=cap)
    today = timezone.localdate()
    assert late.fee_for(school, today - timedelta(days=days), today) == Decimal(expected)


def test_late_fee_is_added_to_overdue_invoices_and_raises_the_balance(invoice):
    rule("once")
    before = set_days_overdue(invoice, 3).balance
    assert late.apply_late_fees() == 1
    invoice.refresh_from_db()
    assert invoice.late_fee == Decimal("50") and invoice.balance == before + 50
    assert late.apply_late_fees() == 0  # nothing new the second time


def test_rte_children_get_no_late_fee(invoice):
    rule("once")
    set_days_overdue(invoice, 3)
    invoice.student.is_rte = True
    invoice.student.save()
    assert late.apply_late_fees() == 0


def test_late_fee_waits_while_a_upi_payment_is_being_checked(invoice):
    rule("once")
    set_days_overdue(invoice, 3)
    UpiSubmission.objects.create(invoice=invoice, amount=invoice.balance, utr="123456789012",
                                 paid_on=timezone.localdate(), screenshot="x.png", screenshot_type="image/png")
    assert late.apply_late_fees() == 0


def test_money_paid_before_the_due_date_is_not_charged_late_when_entered_afterwards(invoice):
    rule("daily", amount=10)
    set_days_overdue(invoice, 5)
    full = invoice.balance
    late.apply_late_fees()
    services.record_payment(None, invoice, amount=full, mode="cash", paid_on=invoice.due_date)
    invoice.refresh_from_db()
    assert (invoice.late_fee, invoice.status) == (Decimal("0"), "paid")


def test_principal_can_waive_a_late_fee_and_it_stays_waived(invoice, client_for, staff):  # noqa: F811
    rule("once")
    before = set_days_overdue(invoice, 3).balance
    late.apply_late_fees()
    url = f"/api/v1/fees/invoices/{invoice.pk}/waive-late-fee/"
    assert staff.post(url, {"reason": "Illness"}, format="json").status_code == 403
    response = client_for("principal").post(url, {"reason": "Illness"}, format="json")
    assert response.status_code == 200, response.data
    assert Decimal(response.data["late_fee"]) == 0 and Decimal(response.data["balance"]) == before
    assert late.apply_late_fees() == 0


def test_daily_reminder_adds_the_late_fee_names_the_child_and_skips_rte(invoice, settings, current, class1):  # noqa: F811
    settings.WHATSAPP_ENABLED = True
    rule("once")
    set_days_overdue(invoice, 3)
    other = make_student(current, class1, "Kabir")
    other.is_rte = True
    other.save()
    Invoice.objects.create(number="INV-X", student=other, session=current, school_class=class1,
                           due_date=invoice.due_date, gross_amount=100)
    call_command("send_fee_reminders")
    message = OutgoingMessage.objects.get(event="fee.reminder")
    assert "your ward Miss Riya Verma" in message.text
    assert "late fee of ₹50" in message.text


def test_late_fee_settings_can_be_saved(client_for, seeded):
    response = client_for("admin").patch("/api/v1/school/settings/", {
        "late_fee_kind": "daily", "late_fee_amount": "10", "late_fee_grace_days": 5, "late_fee_max": "500"}, format="json")
    assert response.status_code == 200, response.data
    assert SchoolProfile.get().late_fee_kind == "daily"
