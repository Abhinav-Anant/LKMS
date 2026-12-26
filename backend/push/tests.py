from datetime import timedelta
from types import SimpleNamespace

import pytest
from django.utils import timezone
from pywebpush import WebPushException
from rest_framework.test import APIClient

from conftest import as_user
from core.notify import notify
from messaging.models import OptOut
from push import keys, service
from push.models import PushMessage, PushSubscription
from users.parent_login import parent_user

pytestmark = pytest.mark.django_db
PHONE = "9829011111"
S = PushMessage.Status
URL = "/api/v1/parent/push/"


def device(name="a"):
    return {"endpoint": f"https://fcm.googleapis.com/fcm/send/{name}", "keys": {"p256dh": "B" * 87, "auth": "a" * 22}}


@pytest.fixture
def parent(school, settings):
    settings.WHATSAPP_QUIET_HOURS = (0, 0)
    user = parent_user(PHONE)
    client = as_user(user)
    assert client.post(URL, device(), format="json").status_code == 204
    PushMessage.objects.all().delete()  # the welcome message has its own test
    return SimpleNamespace(user=user, client=client, child=school["students"][0])


@pytest.fixture
def sent(monkeypatch):
    calls = []
    monkeypatch.setattr(service, "deliver", lambda sub, payload, contact: calls.append((sub.endpoint, payload)))
    return calls


def absent(student):
    notify("attendance.absent", student=student, date=timezone.localdate())


def test_parent_message_reaches_the_app_even_without_whatsapp(parent, sent, settings):
    settings.WHATSAPP_ENABLED = False
    OptOut.objects.create(phone=PHONE)
    absent(parent.child)
    assert service.send_due() == 1
    payload = sent[0][1]
    assert payload["url"] == f"/parent/children/{parent.child.pk}"
    assert payload["body"].startswith("Riya Verma was marked absent")
    assert "To stop these messages" not in payload["body"]
    assert service.send_due() == 0


def test_sign_in_codes_are_never_pushed(parent):
    APIClient().post("/api/v1/auth/parent/request-code/", {"phone": PHONE}, format="json")
    assert not PushMessage.objects.exists()


def test_nothing_is_queued_for_parents_without_the_app(school):
    absent(school["students"][0])
    assert not PushMessage.objects.exists()


def test_quiet_hours_hold_notifications(parent, sent, settings):
    hour = timezone.localtime().hour
    settings.WHATSAPP_QUIET_HOURS = (hour, (hour + 1) % 24)
    absent(parent.child)
    assert service.send_due() == 0 and not sent


@pytest.mark.parametrize("code,kept", [(410, False), (500, True)])
def test_dead_devices_are_forgotten_and_others_retried(parent, monkeypatch, code, kept):
    def fail(*args):
        raise WebPushException("no", response=SimpleNamespace(status_code=code, text=""))

    monkeypatch.setattr(service, "deliver", fail)
    absent(parent.child)
    assert service.send_due() == 0
    assert PushSubscription.objects.exists() == kept
    if kept:
        row = PushMessage.objects.get()
        assert row.status == S.QUEUED and row.attempts == 1 and row.next_attempt_at > timezone.now()


def test_old_notifications_are_dropped(parent, sent):
    absent(parent.child)
    PushMessage.objects.update(created_at=timezone.now() - timedelta(days=2))
    assert service.send_due() == 0
    assert PushMessage.objects.get().status == S.FAILED


def test_turning_on_confirms_once_and_turning_off_removes(parent):
    assert parent.client.post(URL, device("b"), format="json").status_code == 204
    assert parent.client.post(URL, device("b"), format="json").status_code == 204
    assert PushMessage.objects.count() == 1
    assert parent.client.delete(URL, {"endpoint": device("b")["endpoint"]}, format="json").status_code == 204
    assert PushSubscription.objects.count() == 1


def test_a_shared_phone_follows_the_signed_in_parent(parent):
    from students.models import Guardian, StudentGuardian

    mother = Guardian.objects.create(full_name="Sunita Verma", phone="9829022222")
    StudentGuardian.objects.create(student=parent.child, guardian=mother, relationship="mother")
    absent(parent.child)
    other = as_user(parent_user(mother.phone))
    assert other.post(URL, device(), format="json").status_code == 204
    assert PushSubscription.objects.get().user.phone == mother.phone
    assert not PushMessage.objects.filter(body__contains="absent").exists()


@pytest.mark.parametrize("endpoint", ["http://fcm.googleapis.com/x", "https://127.0.0.1/x",
                                      "https://evilfcm.googleapis.com.example.org/x"])
def test_only_real_push_services_are_accepted(parent, endpoint):
    assert parent.client.post(URL, {**device(), "endpoint": endpoint}, format="json").status_code == 400


def test_staff_cannot_register_a_device(client_for):
    assert client_for("admin").post(URL, device(), format="json").status_code == 403


def test_public_key_is_stable_and_follows_the_secret(parent, settings):
    first = parent.client.get(URL).json()["public_key"]
    assert first == keys.public_key() and len(first) == 87
    settings.SECRET_KEY = "another"
    assert keys.public_key() != first


def test_real_encryption_accepts_our_key(monkeypatch):
    """Run pywebpush for real, stopping only at the network."""
    import base64
    import os

    import requests
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    point = ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()  # noqa: E731
    posted = []
    monkeypatch.setattr(requests, "post", lambda url, **kw: posted.append(kw) or SimpleNamespace(status_code=201, text="", headers={}))
    sub = PushSubscription(endpoint=device()["endpoint"], p256dh=b64(point), auth=b64(os.urandom(16)))
    service.deliver(sub, {"title": "t"}, "mailto:a@example.com")
    assert posted[0]["headers"]["authorization"].startswith("vapid ")


def test_manifest_and_icons_come_from_the_school(school, client):
    data = client.get("/api/v1/app/manifest.webmanifest").json()
    assert data["start_url"] == "/parent" and data["display"] == "standalone"
    response = client.get("/api/v1/app/icon-192.png")
    assert response["Content-Type"] == "image/png" and response.content.startswith(b"\x89PNG")
    assert client.get("/api/v1/app/icon-9000.png").status_code == 404
