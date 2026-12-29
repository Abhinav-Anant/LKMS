import io

import pytest
from openpyxl import load_workbook

from core.models import AuditLog
from udise.models import ApaarConsent

pytestmark = pytest.mark.django_db

PEN, APAAR = "12345678901", "123456789012"


def url(student, tail=""):
    return f"/api/v1/udise/students/{student.pk}/{tail}"


def consent(client, student, decision="given", **extra):
    return client.post(url(student, "consent/"), {
        "decision": decision, "signed_by": "Amit Verma", "relationship": "Father", "proof_type": "aadhaar",
        "proof_last4": "0123", "signed_on": "2026-08-01", **extra}, format="json")


def sheets(response):
    book = load_workbook(io.BytesIO(response.content))
    out = []
    for sheet in book.worksheets:
        rows = list(sheet.iter_rows(values_only=True))
        out.append([dict(zip(rows[0], row)) for row in rows[1:]])
    return out


def test_apaar_id_needs_consent_and_refusals_are_kept(school, client_for):
    riya = school["students"][0]
    office = client_for("office")
    assert office.get(url(riya)).data["apaar_status"] == "not_asked"
    assert office.patch(url(riya), {"apaar_id": APAAR}, format="json").status_code == 400
    assert consent(office, riya, "withdrawn").status_code == 400  # nothing to withdraw
    assert consent(office, riya, "refused").status_code == 201
    assert office.patch(url(riya), {"apaar_id": APAAR}, format="json").status_code == 400
    assert consent(office, riya, "given").status_code == 201
    saved = office.patch(url(riya), {"apaar_id": APAAR, "pen": PEN, "bpl": False}, format="json")
    assert saved.status_code == 200, saved.data
    withdrawn = consent(office, riya, "withdrawn")
    assert withdrawn.data["apaar_status"] == "withdrawn"
    assert [c["decision"] for c in withdrawn.data["consents"]] == ["withdrawn", "given", "refused"]
    # Other details can still be saved while the old ID is on file.
    assert office.patch(url(riya), {"apaar_id": APAAR, "height_cm": 110}, format="json").status_code == 200
    assert ApaarConsent.objects.count() == 3
    assert AuditLog.objects.filter(action="udise.apaar_refused").exists()


def test_pen_is_checked(school, client_for):
    riya, kabir = school["students"]
    office = client_for("office")
    assert office.patch(url(riya), {"pen": "123"}, format="json").status_code == 400
    assert office.patch(url(riya), {"pen": PEN}, format="json").status_code == 200
    assert office.patch(url(kabir), {"pen": PEN}, format="json").status_code == 400
    assert client_for("teacher").get(url(riya)).status_code == 403


def test_export_is_for_admin_and_principal_and_leaves_out_unconsented_apaar(school, client_for):
    riya, kabir = school["students"]
    riya.aadhaar_number = "234567890123"
    riya.first_name = "=Riya"
    riya.save()
    office, principal = client_for("office"), client_for("principal")
    consent(office, riya, "given")
    office.patch(url(riya), {"apaar_id": APAAR, "pen": PEN}, format="json")
    consent(office, riya, "withdrawn")

    assert office.get("/api/v1/udise/export/").status_code == 403
    response = principal.get("/api/v1/udise/export/")
    assert response.status_code == 200
    students, missing = sheets(response)
    first, second = students
    assert first["Student Aadhaar"] == "234567890123" and first["PEN"] == PEN
    assert not first["APAAR ID"] and first["APAAR consent"] == "Consent withdrawn"
    assert first["Student name"] == "=RIYA VERMA"  # kept as text, not a formula
    assert second["Student Aadhaar"] == "999999999999" and second["APAAR consent"] == "Not asked"
    assert second["Admitted under RTE 12(1)(c)"] == "2-No" and second["Father's name"] == "Amit Verma"
    assert "APAAR consent form" in missing[1]["Still needed"]


def test_export_adds_up_the_years_rte_claims(school, client_for):
    riya = school["students"][0]
    principal = client_for("principal")
    seat = principal.post("/api/v1/rte/seats/", {
        "student": riya.pk, "entry_session": school["session"].pk,
        "entry_class": school["section"].school_class_id}, format="json").data["id"]
    for number, amount in ((1, "3000"), (2, "2500")):
        principal.post("/api/v1/rte/claims/", {"seat": seat, "session": school["session"].pk, "instalment": number,
                                               "claimed_amount": amount, "claimed_on": "2026-10-01"}, format="json")
    students, _ = sheets(principal.get("/api/v1/udise/export/"))
    riya_row = next(r for r in students if r["Admission number"] == riya.admission_number)
    assert riya_row["Admitted under RTE 12(1)(c)"] == "1-Yes" and riya_row["RTE amount claimed"] == 5500


def test_consent_forms_print(school, client_for):
    office = client_for("office")
    response = office.get("/api/v1/udise/consent-forms/", {"section": school["section"].pk})
    assert response.status_code == 200 and response.content.startswith(b"%PDF")
    assert office.get("/api/v1/udise/consent-forms/", {"section": "x"}).status_code == 400
