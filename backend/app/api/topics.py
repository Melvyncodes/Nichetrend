from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.schema import TopicCandidate, AgentProfile, SocialAccount, User
from app.schemas.schemas import TopicOut
from app.services.llm_service import extract_trends
from app.services.x_service import x_service

router = APIRouter()


async def _run_discovery(user_id: int, db: AsyncSession):
    """Internal: search X → extract themes → store topics."""
    result = await db.execute(select(AgentProfile).where(AgentProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        return

    result = await db.execute(select(SocialAccount).where(SocialAccount.user_id == user_id))
    account = result.scalar_one_or_none()

    raw_posts = []
    if account and account.auth_token_data:
        access_token = account.auth_token_data.get("access_token", "")
        query = f"{profile.niche} {profile.sub_niche or ''}".strip()
        search_result = await x_service.search_recent(access_token, query, max_results=20)
        tweets = search_result.get("data", [])
        raw_posts = [t["text"] for t in tweets]

    # If no X account or for demo: use placeholder
    if not raw_posts:
        raw_posts = [
            f"The future of {profile.niche} is shifting fast.",
            f"Why most {profile.niche} operators miss the most obvious opportunity.",
            f"{profile.niche} in 2026: less hype, more execution.",
        ]

    themes = await extract_trends(profile.niche, raw_posts)

    for theme in themes:
        if theme.get("is_inflammatory"):
            continue
        topic = TopicCandidate(
            user_id=user_id,
            source="X_Search",
            title_or_topic=theme["title"],
            raw_context=theme["context"],
            score=theme["score"],
            status="pending",
        )
        db.add(topic)

    await db.commit()


@router.post("/refresh")
async def refresh_topics(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    background_tasks.add_task(_run_discovery, current_user.id, db)
    return {"message": "Topic discovery started in background"}


@router.get("/", response_model=List[TopicOut])
async def list_topics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(TopicCandidate)
        .where(TopicCandidate.user_id == current_user.id)
        .order_by(TopicCandidate.score.desc(), TopicCandidate.discovered_at.desc())
        .limit(20)
    )
    return result.scalars().all()
