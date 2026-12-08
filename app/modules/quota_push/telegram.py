import asyncio
import json
import logging
import sys
from pathlib import Path

import aiohttp
from pydantic import BaseModel, Field, SecretStr

from app.core.config.settings import get_settings
from app.core.crypto import TokenEncryptor
from app.core.metadata_store import write_metadata
from app.modules.quota_push.milestones import Totals, notification

logger = logging.getLogger(__name__)


class TelegramDestination(BaseModel):
    token: SecretStr
    chat_id: int = Field(gt=0)


class TelegramBaseline(BaseModel):
    chat_id: int
    totals: Totals


def destination_path() -> Path:
    return get_settings().data_dir / "quota-telegram.enc"


async def deliver_telegram(totals: Totals) -> None:
    path = destination_path()
    destination = TelegramDestination.model_validate_json(TokenEncryptor().decrypt(path.read_bytes()))
    state_path = path.with_name("quota-telegram-state.json")
    baseline = TelegramBaseline.model_validate_json(state_path.read_bytes()) if state_path.exists() else None
    if baseline and baseline.chat_id == destination.chat_id and baseline.totals == totals:
        return
    payload = notification(baseline.totals, totals) if baseline and baseline.chat_id == destination.chat_id else None
    state = TelegramBaseline(chat_id=destination.chat_id, totals=totals)
    if payload:
        lines = ["Codex LB · Quota"]
        for window, (before, after) in json.loads(payload).items():
            value = "—" if after is None else f"{after:.1f}%"
            if before is not None and after is not None and before != after:
                value = f"{before:.1f}% → {value}"
            lines.append(f"{window}: {value}")
        token = destination.token.get_secret_value()
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as client:
                async with client.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": destination.chat_id, "text": "\n".join(lines)},
                    allow_redirects=False,
                ) as response:
                    if response.status != 200:
                        logger.warning("Telegram quota delivery returned HTTP %d", response.status)
                        return
                    receipt = await response.json()
                    if not receipt.get("ok") or not receipt.get("result", {}).get("message_id"):
                        logger.warning("Telegram quota delivery missing confirmation")
        except (aiohttp.ClientError, asyncio.TimeoutError):
            # Telegram may already have accepted the message. Avoid resending an uncertain delivery.
            logger.warning("Telegram quota delivery outcome unknown")
    write_metadata(state_path, state.model_dump_json())


if __name__ == "__main__":
    # Receive the token via stdin so it never appears in shell history or process arguments.
    raw = sys.stdin.read()
    try:
        TelegramDestination.model_validate_json(raw)
    except ValueError:
        sys.exit("Expected a JSON object with token and positive chat_id")
    write_metadata(destination_path(), TokenEncryptor().encrypt(raw).decode())
