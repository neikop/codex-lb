from fastapi import APIRouter, Depends, Response
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth.dashboard_access import DashboardPrincipal
from app.core.auth.dependencies import set_dashboard_error_format, validate_dashboard_session
from app.db.models import QuotaPushSubscription
from app.db.session import get_session
from app.modules.quota_push.service import subscribe
from app.modules.quota_push.web_push import BrowserSubscription, PushEndpoint, public_key, signing_key

router = APIRouter(
    prefix="/api/quota-push",
    tags=["dashboard"],
    dependencies=[Depends(validate_dashboard_session), Depends(set_dashboard_error_format)],
)


@router.get("/key")
async def application_server_key() -> str:
    return public_key(signing_key())


@router.put("/subscription", status_code=204)
async def enable_subscription(
    sub: BrowserSubscription,
    principal: DashboardPrincipal = Depends(validate_dashboard_session),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await subscribe(session, sub, principal)
    return Response(status_code=204)


@router.delete("/subscription", status_code=204)
async def disable_subscription(sub: PushEndpoint, session: AsyncSession = Depends(get_session)) -> Response:
    await session.execute(delete(QuotaPushSubscription).where(QuotaPushSubscription.id == sub.subscription_id))
    await session.commit()
    return Response(status_code=204)
