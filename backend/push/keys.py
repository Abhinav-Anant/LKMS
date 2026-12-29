"""The key pair that identifies this server to the browsers' push services (VAPID).

It is derived from SECRET_KEY, so there is nothing to generate or configure. If SECRET_KEY
changes, the app notices the new public key and subscribes again when it is next opened.
"""

import base64
import hashlib
import hmac
from functools import lru_cache

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from django.conf import settings

# Order of the P-256 curve: a private key is a number from 1 to ORDER - 1.
ORDER = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551


def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


@lru_cache(maxsize=4)
def _derive(secret):
    digest = hmac.new(secret.encode(), b"lkms.push.vapid", hashlib.sha512).digest()
    number = int.from_bytes(digest, "big") % (ORDER - 1) + 1
    public = ec.derive_private_key(number, ec.SECP256R1()).public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return _b64(number.to_bytes(32, "big")), _b64(public)


def private_key():
    return _derive(settings.SECRET_KEY)[0]


def public_key():
    return _derive(settings.SECRET_KEY)[1]
