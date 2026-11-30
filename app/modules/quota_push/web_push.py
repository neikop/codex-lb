"""RFC 8291 payload encryption and RFC 8292 application-server authentication."""

import base64
import hashlib
import hmac
import time
from urllib.parse import urlsplit

import aiohttp
import http_ece
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from pydantic import BaseModel, Field, field_validator

from app.core.crypto import get_or_create_key


def _decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


class SubscriptionKeys(BaseModel):
    p256dh: str = Field(pattern=r"^[A-Za-z0-9_-]{87}$")
    auth: str = Field(pattern=r"^[A-Za-z0-9_-]{22}$")

    @field_validator("p256dh")
    @classmethod
    def valid_curve_point(cls, value: str) -> str:
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), _decode(value))
        return value


class PushEndpoint(BaseModel):
    endpoint: str = Field(
        max_length=4096,
        pattern=(
            r"^https://(?:fcm\.googleapis\.com|(?:[a-z0-9-]+\.)*notify\.windows\.com|"
            r"(?:[a-z0-9-]+\.)*push\.apple\.com|updates\.push\.services\.mozilla\.com)/[A-Za-z0-9/_~?=%&.+:-]+$"
        ),
    )

    @property
    def subscription_id(self) -> str:
        return hashlib.sha256(self.endpoint.encode()).hexdigest()


class BrowserSubscription(PushEndpoint):
    keys: SubscriptionKeys


def signing_key() -> ec.EllipticCurvePrivateKey:
    # Domain-separated derivation keeps the VAPID identity stable across replicas and restarts.
    seed = hmac.digest(get_or_create_key(), b"codex-lb/web-push/vapid/v1", "sha512")
    curve = ec.SECP256R1()
    return ec.derive_private_key(int.from_bytes(seed) % (curve.group_order - 1) + 1, curve)


def public_key(key: ec.EllipticCurvePrivateKey) -> str:
    raw = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


async def send_push(client: aiohttp.ClientSession, subscription: BrowserSubscription, payload: bytes) -> int:
    key = signing_key()
    claims = {
        "aud": f"https://{urlsplit(subscription.endpoint).netloc}",
        "exp": int(time.time()) + 3600,
        "sub": "https://github.com/soju06/codex-lb",
    }
    token = jwt.encode(claims, key, algorithm="ES256")
    ciphertext = http_ece.encrypt(
        payload,
        private_key=ec.generate_private_key(ec.SECP256R1()),
        dh=_decode(subscription.keys.p256dh),
        auth_secret=_decode(subscription.keys.auth),
        version="aes128gcm",
    )
    async with client.post(
        subscription.endpoint,
        data=ciphertext,
        headers={
            "Authorization": f"vapid t={token}, k={public_key(key)}",
            "Content-Encoding": "aes128gcm",
            "Content-Type": "application/octet-stream",
            "TTL": "300",
            "Urgency": "normal",
        },
        allow_redirects=False,
    ) as response:
        return response.status
