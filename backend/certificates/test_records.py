import io

import pytest
from openpyxl import load_workbook

from certificates.models import BonafideCertificate
from conftest import png_file
from students.models import Student

pytestmark = pytest.mark.django_db


def test_bonafide_is_numbered_frozen_and_cancelled_by_the_principal(school, client_for):
    riya, kabir = school["students"]
    office, principal = client_for("office"), client_for("principal")
    made = office.post("/api/v1/certificates/bonafide/", {"student": riya.pk, "purpose": "Bank <account> & more"}, format="json")
    assert made.status_code == 201, made.data
    assert made.data["number"] == f"BON/{school['session'].name}/0001" and made.data["class_label"] == "Class 1 A"
    riya.first_name = "Changed"
    riya.save()
    certificate = BonafideCertificate.objects.get()
    assert certificate.details["name"] == "Riya Verma"
    base = f"/api/v1/certificates/bonafide/{certificate.pk}/"
    assert office.get(base + "pdf/").content.startswith(b"%PDF")
    assert office.post(base + "cancel/", {"reason": "x"}, format="json").status_code == 403
    assert principal.post(base + "cancel/", {"reason": "Wrong purpose"}, format="json").status_code == 200
    assert principal.get(base + "pdf/").content.startswith(b"%PDF")

    Student.objects.filter(pk=kabir.pk).update(status=Student.Status.LEFT)
    refused = office.post("/api/v1/certificates/bonafide/", {"student": kabir.pk, "purpose": "x"}, format="json")
    assert refused.status_code == 400
    assert client_for("teacher").get(base + "pdf/").status_code == 403


def test_id_cards_print_with_and_without_photos(school, client_for):
    riya = school["students"][0]
    riya.photo.save("p.png", png_file(), save=True)
    office = client_for("office")
    assert office.get("/api/v1/certificates/id-cards/").status_code == 400  # must say which
    for query in ({"section": school["section"].pk}, {"student": riya.pk}, {"all": "1"}):
        response = office.get("/api/v1/certificates/id-cards/", query)
        assert response.status_code == 200 and response.content.startswith(b"%PDF"), query
    assert client_for("teacher").get("/api/v1/certificates/id-cards/", {"all": "1"}).status_code == 403


def test_admission_register_lists_everyone_in_number_order(school, client_for):
    riya, kabir = school["students"]
    Student.objects.filter(pk=riya.pk).update(admission_number="10")
    Student.objects.filter(pk=kabir.pk).update(admission_number="9", status=Student.Status.LEFT)
    office = client_for("office")
    assert office.get("/api/v1/certificates/admission-register/").content.startswith(b"%PDF")
    response = office.get("/api/v1/certificates/admission-register/", {"download": "xlsx"})
    rows = list(load_workbook(io.BytesIO(response.content)).active.iter_rows(values_only=True))
    assert [r[0] for r in rows[1:]] == ["9", "10"]
    assert rows[1][-1] == "Left school" and rows[2][3] == "Amit Verma"
