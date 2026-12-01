import base64
import json
from unittest.mock import AsyncMock

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from app.modules.quota_push import service

pytestmark = pytest.mark.integration


def _subscription():
    key = ec.generate_private_key(ec.SECP256R1()).public_key()
    raw = key.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    return {
        "endpoint": "https://web.push.apple.com/Qexample",
        "keys": {
            "p256dh": base64.urlsafe_b64encode(raw).decode().rstrip("="),
            "auth": base64.urlsafe_b64encode(b"0123456789abcdef").decode().rstrip("="),
        },
    }


@pytest.mark.asyncio
async def test_quota_push_subscription_lifecycle(async_client, monkeypatch):
    sample = AsyncMock(return_value=(94, 12))
    send = AsyncMock(side_effect=[503, 201, 410])
    monkeypatch.setattr(service, "remaining", sample)
    monkeypatch.setattr(service, "send_push", send)
    sub = _subscription()
    path = "/api/quota-push/subscription"
    key = (await async_client.get("/api/quota-push/key")).json()
    assert len(key) == 87 and (await async_client.get("/api/quota-push/key")).json() == key
    assert (await async_client.put(path, json=sub)).status_code == 204
    sample.return_value = (78, 90)
    assert (await async_client.put(path, json=sub)).status_code == 204
    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    assert send.await_count == 2
    assert send.await_args is not None
    assert json.loads(send.await_args.args[2]) == {"5h": [94, 78], "Weekly": [12, 90]}
    sample.return_value = (69, 90)
    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    assert send.await_count == 3

    assert (await async_client.put(path, json=sub)).status_code == 204
    assert (await async_client.request("DELETE", path, json={"endpoint": sub["endpoint"]})).status_code == 204
    sample.return_value = (1, 1)
    await service.deliver_quota_alerts()
    assert send.await_count == 3


@pytest.mark.asyncio
async def test_quota_push_rejects_non_provider_destination(async_client):
    sub = _subscription()
    sub["endpoint"] = "https://example.org/endpoint"
    assert (await async_client.put("/api/quota-push/subscription", json=sub)).status_code == 422


def test_quota_push_migration_round_trip(tmp_path):
    from alembic import command
    from sqlalchemy import create_engine, inspect

    from app.db.migrate import _build_alembic_config, run_upgrade

    database = tmp_path / "push.sqlite"
    url = f"sqlite+aiosqlite:///{database}"
    config = _build_alembic_config(url)
    engine = create_engine(f"sqlite:///{database}")
    try:
        run_upgrade(url, "head", bootstrap_legacy=False)
        assert inspect(engine).has_table("quota_push_subscriptions")
        command.downgrade(config, "20260918_000000_merge_scim_and_overflow_heads")
        assert not inspect(engine).has_table("quota_push_subscriptions")
        command.upgrade(config, "head")
        assert inspect(engine).has_table("quota_push_subscriptions")
    finally:
        engine.dispose()


@pytest.mark.asyncio
async def test_push_provider_can_verify_signature_and_browser_can_decrypt(monkeypatch):
    from contextlib import asynccontextmanager
    from types import SimpleNamespace

    import aiohttp
    import http_ece
    import jwt

    from app.modules.quota_push.web_push import BrowserSubscription, public_key, send_push, signing_key

    private = ec.generate_private_key(ec.SECP256R1())
    sub = _subscription()
    raw = private.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
    sub["keys"]["p256dh"] = base64.urlsafe_b64encode(raw).decode().rstrip("=")
    payload = b'{"5h":[94,78]}'

    @asynccontextmanager
    async def receive(url, *, data, headers, allow_redirects):
        assert url == sub["endpoint"] and not allow_redirects
        token, key = headers["Authorization"].removeprefix("vapid t=").split(", k=")
        assert key == public_key(signing_key())
        claims = jwt.decode(
            token, signing_key().public_key(), algorithms=["ES256"], audience="https://web.push.apple.com"
        )
        assert claims["sub"].startswith("https://")
        assert (
            http_ece.decrypt(
                data, private_key=private, auth_secret=b"0123456789abcdef", version=headers["Content-Encoding"]
            )
            == payload
        )
        yield SimpleNamespace(status=201)

    async with aiohttp.ClientSession() as client:
        monkeypatch.setattr(client, "post", receive)
        assert await send_push(client, BrowserSubscription.model_validate(sub), payload) == 201


@pytest.mark.asyncio
async def test_revoked_subscription_is_removed_before_delivery(async_client, monkeypatch):
    sample = AsyncMock(return_value=(94, 12))
    send = AsyncMock()
    monkeypatch.setattr(service, "remaining", sample)
    monkeypatch.setattr(service, "send_push", send)
    assert (await async_client.put("/api/quota-push/subscription", json=_subscription())).status_code == 204
    authorized = AsyncMock(return_value=False)
    monkeypatch.setattr(service.RegisteredSubscription, "still_authorized", authorized)
    sample.return_value = (78, 12)
    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    authorized.assert_awaited_once()
    send.assert_not_awaited()


@pytest.mark.asyncio
async def test_telegram_quota_without_subscribed_browser(async_client, tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from app.core.crypto import TokenEncryptor
    from app.modules.quota_push import telegram

    config = tmp_path / "quota-telegram.enc"
    config.write_bytes(TokenEncryptor().encrypt('{"token":"test","chat_id":123}'))
    monkeypatch.setattr(service, "destination_path", lambda: config)
    monkeypatch.setattr(telegram, "destination_path", lambda: config)
    sample = AsyncMock(side_effect=[(94, 12), (78, 90), (78, 90)])
    monkeypatch.setattr(service, "remaining", sample)
    session = MagicMock()
    client = session.return_value.__aenter__.return_value
    client.post = MagicMock()
    response = client.post.return_value.__aenter__.return_value
    response.status = 200
    response.json = AsyncMock(return_value={"ok": True, "result": {"message_id": 1}})
    monkeypatch.setattr(telegram.aiohttp, "ClientSession", session)

    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    await service.deliver_quota_alerts()
    client.post.assert_called_once()
    assert client.post.call_args.kwargs["json"] == {
        "chat_id": 123,
        "text": "Codex LB · Quota\n5h: 94.0% → 78.0%\nWeekly: 12.0% → 90.0%",
    }
