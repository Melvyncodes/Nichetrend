from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.schema import ContentDraft, AgentProfile, TopicCandidate, SocialAccount, ActionLog, User
from app.schemas.schemas import DraftOut
from app.services.llm_service import generate_post_variants, select_best_variant
from app.services.safety_service import SafetyModule
from app.services.x_service import x_service

router = APIRouter()


async def _generate_draft_for_user(user_id: int, db: AsyncSession):
    """Background task: pick top topic → generate → safety check → save draft."""
    result = await db.execute(select(AgentProfile).where(AgentProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if not profile:
        return

    result = await db.execute(
        select(TopicCandidate)
        .where(TopicCandidate.user_id == user_id, TopicCandidate.status == "pending")
        .order_by(TopicCandidate.score.desc())
        .limit(1)
    )
    topic = result.scalar_one_or_none()
    if not topic:
        return

    variants = await generate_post_variants(profile, topic)
    best = select_best_variant(variants, min_score=75)
    if not best:
        return

    safety = SafetyModule(db)
    is_safe, reason = await safety.validate_post(user_id, best["content"], profile.banned_phrases or "")
    if not is_safe:
        await safety.log_action(user_id, "safety_block", {"content": best["content"]}, "blocked", reason)
        return

    draft = ContentDraft(
        user_id=user_id,
        type="post",
        topic_candidate_id=topic.id,
        content=best["content"],
        variant_label=best.get("style_label", ""),
        quality_score=best.get("quality_score", 0),
        status="draft",
    )
    db.add(draft)
    topic.status = "used"
    await db.commit()


@router.post("/generate")
async def generate_drafts(
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    background_tasks.add_task(_generate_draft_for_user, current_user.id, db)
    return {"message": "Draft generation started"}


@router.get("/", response_model=List[DraftOut])
async def list_drafts(
    status: str = "draft",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ContentDraft)
        .where(ContentDraft.user_id == current_user.id, ContentDraft.status == status)
        .order_by(ContentDraft.created_at.desc())
    )
    return result.scalars().all()


@router.post("/{draft_id}/approve")
async def approve_draft(
    draft_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ContentDraft).where(
            ContentDraft.id == draft_id, ContentDraft.user_id == current_user.id
        )
    )
    draft = result.scalar_one_or_none()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    if draft.status != "draft":
        raise HTTPException(status_code=400, detail=f"Draft is already {draft.status}")

    # Attempt to publish via X API
    result = await db.execute(
        select(SocialAccount).where(SocialAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()

    if account and account.auth_token_data:
        access_token = account.auth_token_data.get("access_token", "")
        tweet_result = await x_service.post_tweet(access_token, draft.content)

        if "data" in tweet_result:
            draft.status = "published"
            log = ActionLog(
                user_id=current_user.id,
                action_type="post_published",
                payload={"draft_id": draft_id, "tweet_id": tweet_result["data"]["id"]},
                result="success",
            )
        else:
            draft.status = "approved"  # Approved but failed to post — hold for retry
            log = ActionLog(
                user_id=current_user.id,
                action_type="post_publish_failed",
                payload={"draft_id": draft_id},
                result="failed",
                error_message=str(tweet_result),
            )
        db.add(log)
    else:
        # No X account connected yet — just mark approved
        draft.status = "approved"

    await db.commit()
    return {"status": draft.status, "draft_id": draft_id}


@router.post("/{draft_id}/reject")
async def reject_draft(
    draft_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ContentDraft).where(
            ContentDraft.id == draft_id, ContentDraft.user_id == current_user.id
        )
    )
    draft = result.scalar_one_or_none()
    if not draft:
        raise HTTPException(status_code=404, detail="Draft not found")
    draft.status = "rejected"
    await db.commit()
    return {"status": "rejected", "draft_id": draft_id}
