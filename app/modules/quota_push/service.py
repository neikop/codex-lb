import asyncio
import json
import logging

import aiohttp
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.dashboard_access import DashboardPrincipal, Permission, Scope, scope_satisfies
from app.core.auth.dashboard_mode import DashboardAuthMode
from app.core.auth.dashboard_users_cache import get_dashboard_users_cache
from app.core.config.settings import get_settings
from app.core.config.settings_cache import get_settings_cache
from app.core.crypto import TokenEncryptor
from app.db.models import QuotaPushSubscription
from app.db.session import get_background_session
from app.modules.accounts.mappers import build_account_summaries
from app.modules.accounts.repository import AccountsRepository
from app.modules.dashboard_roles.service import resolve_role_grants
from app.modules.quota_push.web_push import BrowserSubscription, send_push
from app.modules.usage.repository import UsageRepository

logger = logging.getLogger(__name__)
type Totals = tuple[float | None, float | None]


async def remaining(session: AsyncSession) -> Totals:
    usage_repo = UsageRepository(session)
    accounts = build_account_summaries(
        accounts=await AccountsRepository(session).list_accounts(),
        primary_usage=await usage_repo.latest_by_account(window="primary"),
        secondary_usage=await usage_repo.latest_by_account(window="secondary"),
        monthly_usage=await usage_repo.latest_by_account(window="monthly"),
        encryptor=TokenEncryptor(),
        include_auth=False,
        redact_identity=True,
    )
    usage = [account.usage for account in accounts if account.usage]
    short = [row.primary_remaining_percent for row in usage if row.primary_remaining_percent is not None]
    weekly = [row.secondary_remaining_percent for row in usage if row.secondary_remaining_percent is not None]
    return (sum(short) / len(accounts) if short else None, sum(weekly) / len(accounts) if weekly else None)


class RegisteredSubscription(BrowserSubscription):
    user_id: str | None
    is_guest: bool
    auth_mode: DashboardAuthMode
    generation: int | None

    async def still_authorized(self) -> bool:
        if self.auth_mode != get_settings().dashboard_auth_mode:
            return False
        if self.user_id:
            user = await get_dashboard_users_cache().get_user(self.user_id)
            return bool(
                user
                and user.status == "active"
                and user.session_generation == self.generation
                and scope_satisfies(resolve_role_grants(user.role).get(Permission.DASHBOARD_READ), Scope.ALL)
            )
        if self.is_guest:
            settings = await get_settings_cache().get()
            return settings.guest_access_enabled and settings.guest_session_generation == self.generation
        if self.auth_mode == DashboardAuthMode.DISABLED:
            return True
        state = await get_dashboard_users_cache().local_auth_state()
        return not state.requires_auth and not (await get_settings_cache().get()).totp_required_on_login


async def subscribe(session: AsyncSession, sub: BrowserSubscription, principal: DashboardPrincipal) -> None:
    generation = None
    if principal.user_id:
        user = await get_dashboard_users_cache().get_user(principal.user_id)
        generation = user.session_generation if user else None
    elif principal.role == "guest":
        generation = (await get_settings_cache().get()).guest_session_generation
    registered = RegisteredSubscription(
        **sub.model_dump(),
        user_id=principal.user_id,
        is_guest=principal.role == "guest",
        generation=generation,
        auth_mode=get_settings().dashboard_auth_mode,
    )
    existing = await session.get(QuotaPushSubscription, sub.subscription_id)
    encryptor = TokenEncryptor()
    if existing is not None:
        if encryptor.decrypt(existing.details) != registered.model_dump_json():
            existing.details = encryptor.encrypt(registered.model_dump_json())
            await session.commit()
        return
    primary, weekly = await remaining(session)
    insert = pg_insert if session.get_bind().dialect.name == "postgresql" else sqlite_insert
    await session.execute(
        insert(QuotaPushSubscription)
        .values(
            id=sub.subscription_id,
            details=encryptor.encrypt(registered.model_dump_json()),
            primary=primary,
            weekly=weekly,
        )
        .on_conflict_do_nothing(index_elements=["id"])
    )
    await session.commit()


def notification(before: Totals, after: Totals) -> str | None:
    changes = {}
    for window, previous, current in zip(("5h", "Weekly"), before, after, strict=True):
        if previous is None or current is None:
            continue
        if any(previous < mark <= current or current <= mark < previous for mark in range(10, 100, 10)):
            changes[window] = [previous, current]
    return json.dumps(changes) if changes else None


async def _deliver(client: aiohttp.ClientSession, row: QuotaPushSubscription, totals: Totals) -> None:
    before = (row.primary, row.weekly)
    if before == totals:
        return
    match = (QuotaPushSubscription.id == row.id, QuotaPushSubscription.details == row.details)
    statement = update(QuotaPushSubscription).where(*match).values(primary=totals[0], weekly=totals[1])
    payload = notification(before, totals)
    if payload:
        sub = RegisteredSubscription.model_validate_json(TokenEncryptor().decrypt(row.details))
        if not await sub.still_authorized():
            async with get_background_session() as session:
                await session.execute(delete(QuotaPushSubscription).where(*match))
                await session.commit()
            return
        status = await send_push(client, sub, payload.encode())
        if status in (404, 410):
            statement = delete(QuotaPushSubscription).where(*match)
        elif not 200 <= status < 300:
            logger.warning("Quota push provider returned HTTP %d", status)
            return
    async with get_background_session() as session:
        await session.execute(statement)
        await session.commit()


async def deliver_quota_alerts() -> None:
    async with get_background_session() as session:
        rows = list(await session.scalars(select(QuotaPushSubscription)))
        if not rows:
            return
        totals = await remaining(session)
        session.expunge_all()
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as client:
        for start in range(0, len(rows), 8):
            results = await asyncio.gather(
                *(_deliver(client, row, totals) for row in rows[start : start + 8]), return_exceptions=True
            )
            for result in results:
                if isinstance(result, Exception):
                    # Provider exceptions may contain private subscription URLs.
                    logger.warning("Quota notification delivery failed (%s)", type(result).__name__)
