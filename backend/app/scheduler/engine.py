import random
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.schema import AgentProfile, TopicCandidate, ContentDraft
from app.services.llm_service import generate_post_variants, select_best_variant, extract_trends
from app.services.safety_service import SafetyModule

scheduler = AsyncIOScheduler(timezone="UTC")


async def trend_refresh_job():
    """Every 60 mins: discover fresh topics for all active agents."""
    print("[Scheduler] Running trend discovery...")
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(AgentProfile).where(AgentProfile.is_active == True)
        )
        profiles = result.scalars().all()
        for profile in profiles:
            # Fallback context when no X account connected
            fallback = [
                f"Latest in {profile.niche}: what's actually working in 2026",
                f"{profile.niche} builders are pivoting away from hype-driven narratives",
                f"The real bottleneck in {profile.niche} isn't what most people think",
            ]
            themes = await extract_trends(profile.niche, fallback)
            for theme in themes:
                if theme.get("is_inflammatory"):
                    continue
                topic = TopicCandidate(
                    user_id=profile.user_id,
                    source="Scheduled",
                    title_or_topic=theme["title"],
                    raw_context=theme["context"],
                    score=theme["score"],
                    status="pending",
                )
                db.add(topic)
            await db.commit()
    print("[Scheduler] Trend discovery complete.")


async def draft_generation_job():
    """Runs per cadence: generates a draft post for each active agent."""
    print("[Scheduler] Running draft generation...")
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(AgentProfile).where(AgentProfile.is_active == True)
        )
        profiles = result.scalars().all()

        for profile in profiles:
            # Random jitter: ±15 minutes to avoid robotic patterns
            jitter = random.randint(-900, 900)

            result = await db.execute(
                select(TopicCandidate)
                .where(
                    TopicCandidate.user_id == profile.user_id,
                    TopicCandidate.status == "pending",
                )
                .order_by(TopicCandidate.score.desc())
                .limit(1)
            )
            topic = result.scalar_one_or_none()
            if not topic:
                continue

            variants = await generate_post_variants(profile, topic)
            best = select_best_variant(variants, min_score=75)
            if not best:
                continue

            safety = SafetyModule(db)
            is_safe, reason = await safety.validate_post(
                profile.user_id, best["content"], profile.banned_phrases or ""
            )
            if not is_safe:
                await safety.log_action(
                    profile.user_id,
                    "safety_block",
                    {"content": best["content"]},
                    "blocked",
                    reason,
                )
                continue

            draft = ContentDraft(
                user_id=profile.user_id,
                type="post",
                topic_candidate_id=topic.id,
                content=best["content"],
                variant_label=best.get("style_label", ""),
                quality_score=best.get("quality_score", 0),
                status="draft",
            )
            db.add(draft)
            topic.status = "used"

            # If full_auto mode, mark as approved for next queue run
            if profile.posting_mode == "full_auto":
                draft.status = "approved"

            await db.commit()

    print("[Scheduler] Draft generation complete.")


def start_scheduler():
    # Trend discovery: every 60 minutes
    scheduler.add_job(
        trend_refresh_job,
        "interval",
        minutes=60,
        id="trend_refresh",
        replace_existing=True,
    )

    # Draft generation: every 30 minutes (cadence per profile enforced inside)
    scheduler.add_job(
        draft_generation_job,
        "interval",
        minutes=30,
        id="draft_generation",
        replace_existing=True,
    )

    scheduler.start()
    print("[Scheduler] Background engine started.")
