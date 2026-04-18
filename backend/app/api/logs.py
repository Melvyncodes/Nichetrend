from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.schema import ActionLog, User
from app.schemas.schemas import ActionLogOut

router = APIRouter()


@router.get("/", response_model=List[ActionLogOut])
async def list_logs(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ActionLog)
        .where(ActionLog.user_id == current_user.id)
        .order_by(ActionLog.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
