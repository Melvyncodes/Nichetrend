import secrets
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.schema import SocialAccount, User
from app.services.x_service import x_service

router = APIRouter()

# In-memory PKCE store (for production: use Redis)
_pkce_store: dict[str, str] = {}


@router.get("/authorize")
async def authorize(current_user: User = Depends(get_current_user)):
    """Returns the X OAuth URL for the frontend to redirect to."""
    state = secrets.token_urlsafe(16)
    verifier, challenge = x_service.generate_pkce_pair()
    _pkce_store[state] = verifier
    url = x_service.build_auth_url(state, challenge)
    return {"url": url}


@router.get("/callback")
async def callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
):
    verifier = _pkce_store.pop(state, None)
    if not verifier:
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")

    token_data = await x_service.exchange_code(code, verifier)
    if "error" in token_data:
        raise HTTPException(status_code=400, detail=token_data.get("error_description", "X auth failed"))

    access_token = token_data["access_token"]

    # Get X username
    me_data = await x_service.get_me(access_token)
    x_username = me_data.get("data", {}).get("username", "unknown")
    x_user_id = me_data.get("data", {}).get("id", "")

    # NOTE: In production, use proper user identification from session.
    # For now, we will redirect the frontend with a success indicator.
    # The frontend should associate this via a pending connection flow.

    redirect_url = f"{settings.FRONTEND_URL}/dashboard/settings?connection=success&username={x_username}"
    return RedirectResponse(url=redirect_url)


@router.get("/status")
async def connection_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(SocialAccount).where(SocialAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    if not account:
        return {"connected": False}
    return {"connected": True, "username": account.username, "platform": account.platform}


@router.delete("/disconnect")
async def disconnect(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(SocialAccount).where(SocialAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    if account:
        await db.delete(account)
        await db.commit()
    return {"message": "X account disconnected"}
