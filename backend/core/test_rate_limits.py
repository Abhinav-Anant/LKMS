import pytest
from django.core.cache import caches
from rest_framework.test import APIClient, APIRequestFactory

from core.audit import client_ip

pytestmark = pytest.mark.django_db


def attempts(count, address):
    client = APIClient()
    return [client.post("/api/v1/auth/login/", {"username": "x", "password": "y"}, format="json",
                        HTTP_X_FORWARDED_FOR=address(i)).status_code for i in range(count)]


def test_changing_the_forwarded_header_does_not_reset_the_login_limit():
    # Nginx appends the real address, so whatever the visitor typed comes first.
    assert attempts(12, lambda i: f"10.0.0.{i}, 203.0.113.9") == [401] * 10 + [429] * 2


def test_different_visitors_have_their_own_limit():
    assert attempts(12, lambda i: f"203.0.113.{i}") == [401] * 12


def test_audit_address_is_the_one_our_proxy_saw():
    make = APIRequestFactory().get
    assert client_ip(make("/", HTTP_X_FORWARDED_FOR="1.2.3.4, 203.0.113.9")) == "203.0.113.9"
    assert client_ip(make("/", REMOTE_ADDR="203.0.113.7")) == "203.0.113.7"
    assert client_ip(None) is None


def test_limit_counts_are_kept_in_the_database(settings):
    """The migration made the table, so every Gunicorn worker sees the same counts."""
    settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.db.DatabaseCache", "LOCATION": "lkms_cache"}}
    assert attempts(11, lambda i: "203.0.113.9") == [401] * 10 + [429]
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM lkms_cache")
        assert cursor.fetchone()[0] == 1
    caches["default"].clear()
