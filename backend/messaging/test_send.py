import pytest

from academics.models import Section
from messaging import outbox
from messaging.models import OptOut, OutgoingMessage
from messaging.tests import wa  # noqa: F401
from students.models import Guardian, StudentGuardian

pytestmark = pytest.mark.django_db
URL = "/api/v1/whatsapp/send/"


def test_one_student_message_is_personalised(school, wa, client_for):  # noqa: F811
    riya = school["students"][0]
    response = client_for("office").post(URL, {"audience": "student", "student": riya.pk,
                                               "message": "Please bring the form."}, format="json")
    assert response.status_code == 200, response.data
    assert response.data["queued"] == 1
    text = OutgoingMessage.objects.get().text
    assert "Dear Parent, regarding your ward Miss Riya Verma:\n\nPlease bring the form." in text


def test_placeholders_replace_the_greeting(school, wa, client_for):  # noqa: F811
    riya = school["students"][0]
    riya.gender = "M"
    riya.save()
    client_for("admin").post(URL, {"audience": "student", "student": riya.pk,
                                   "message": "{ward} ({first_name}, {class}) did well. {other}"}, format="json")
    text = OutgoingMessage.objects.get().text
    assert "Mr. Riya Verma (Riya, Class 1 A) did well. {other}" in text
    assert "Dear Parent" not in text


def test_whole_school_sends_one_message_per_child(school, wa, client_for):  # noqa: F811
    response = client_for("principal").post(URL, {"audience": "school", "message": "School is closed."}, format="json")
    assert response.data["queued"] == 2
    texts = sorted(m.text for m in OutgoingMessage.objects.all())
    assert "Miss Kabir Verma" in texts[0] and "Miss Riya Verma" in texts[1]


def test_preview_counts_without_sending(school, wa, client_for):  # noqa: F811
    OptOut.objects.create(phone="9829011111")
    other = school["students"][1]
    StudentGuardian.objects.filter(student=other).delete()
    response = client_for("admin").post(URL, {"audience": "school", "message": "Hello", "dry_run": True}, format="json")
    assert response.status_code == 200, response.data
    assert (response.data["recipients"], response.data["opted_out"], response.data["no_phone"]) == (0, 1, 1)
    assert "regarding your ward" in response.data["sample"]
    assert not OutgoingMessage.objects.exists()


def test_class_and_section_audiences(school, wa, client_for, seeded):  # noqa: F811
    admin = client_for("admin")
    cls = school["section"].school_class
    for body, count in [({"audience": "classes", "classes": [cls.pk]}, 2),
                        ({"audience": "classes", "classes": [seeded["nursery"].pk]}, 0),
                        ({"audience": "sections", "sections": [school["section"].pk]}, 2)]:
        response = admin.post(URL, {**body, "message": "Hi", "dry_run": True}, format="json")
        assert response.data["recipients"] == count, body


def test_who_may_send(school, wa, client_for):  # noqa: F811
    body = {"audience": "school", "message": "Hi"}
    assert client_for("office").post(URL, body, format="json").status_code == 403
    assert client_for("teacher").post(URL, {"audience": "student", "student": school["students"][0].pk,
                                            "message": "Hi"}, format="json").status_code == 403


def test_missing_choices_are_rejected(school, wa, client_for):  # noqa: F811
    admin = client_for("admin")
    for body in [{"audience": "student", "message": "Hi"}, {"audience": "classes", "message": "Hi"},
                 {"audience": "school", "message": "  "}]:
        assert admin.post(URL, body, format="json").status_code == 400, body


def test_nothing_is_sent_while_whatsapp_is_off(school, settings, client_for):
    settings.WHATSAPP_ENABLED = False
    response = client_for("admin").post(URL, {"audience": "school", "message": "Hi"}, format="json")
    assert response.status_code == 400
    assert not OutgoingMessage.objects.exists()


def test_broadcasts_wait_behind_other_alerts(school, wa, client_for):  # noqa: F811
    client_for("admin").post(URL, {"audience": "school", "message": "Hi"}, format="json")
    outbox.queue("tc.issued", tc=type("TC", (), {"student": school["students"][0], "number": "TC-1"})())
    assert outbox.due_messages(1)[0].event == "tc.issued"
