from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.schema import AgentProfile, User
from app.schemas.schemas import AgentProfileCreate, AgentProfileOut

router = APIRouter()


@router.put("/profile", response_model=AgentProfileOut)
async def upsert_agent_profile(
    data: AgentProfileCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AgentProfile).where(AgentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile:
        for k, v in data.model_dump().items():
            setattr(profile, k, v)
    else:
        profile = AgentProfile(user_id=current_user.id, **data.model_dump())
        db.add(profile)

    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/profile", response_model=AgentProfileOut)
async def get_agent_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AgentProfile).where(AgentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="Agent profile not found. Please set it up first.")
    return profile


@router.post("/toggle")
async def toggle_agent(
    active: bool,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(AgentProfile).where(AgentProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(status_code=404, detail="No agent profile configured")

    profile.is_active = active
    await db.commit()
    return {"is_active": active, "message": f"Agent {'activated' if active else 'deactivated'}"}
