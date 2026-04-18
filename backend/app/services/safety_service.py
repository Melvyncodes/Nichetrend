from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.schema import ActionLog, ContentDraft

TOXIC_KEYWORDS = [
    "kill", "hate", "destroy", "attack", "racist", "slur", "Nazi", "bomb"
]

POST_HOURLY_CAP = 2
REPLY_HOURLY_CAP = 5


class SafetyModule:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def is_duplicate(self, user_id: int, content: str) -> bool:
        """Check if extremely similar content was generated recently."""
        result = await self.db.execute(
            select(ContentDraft)
            .where(ContentDraft.user_id == user_id)
            .order_by(ContentDraft.created_at.desc())
            .limit(30)
        )
        recent = result.scalars().all()

        content_lower = content.lower()
        for draft in recent:
            existing = draft.content.lower()
            # Simple substring / high overlap check
            if content_lower in existing or existing in content_lower:
                return True
            # Word overlap check (>70% overlap = duplicate)
            words_new = set(content_lower.split())
            words_old = set(existing.split())
            if len(words_new) > 5:
                overlap = len(words_new & words_old) / len(words_new)
                if overlap > 0.7:
                    return True
        return False

    def contains_toxic_content(self, text: str) -> bool:
        text_lower = text.lower()
        return any(kw in text_lower for kw in TOXIC_KEYWORDS)

    def contains_banned_phrases(self, text: str, banned_phrases: str) -> bool:
        if not banned_phrases:
            return False
        phrases = [p.strip().lower() for p in banned_phrases.split(",") if p.strip()]
        text_lower = text.lower()
        return any(phrase in text_lower for phrase in phrases)

    async def check_rate_limit(self, user_id: int, action_type: str, cap: int) -> bool:
        """Returns True if within rate limit (OK to proceed)."""
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        result = await self.db.execute(
            select(func.count(ActionLog.id)).where(
                ActionLog.user_id == user_id,
                ActionLog.action_type == action_type,
                ActionLog.result == "success",
                ActionLog.created_at >= one_hour_ago,
            )
        )
        count = result.scalar_one()
        return count < cap

    async def log_action(
        self,
        user_id: int,
        action: str,
        payload: dict,
        result: str,
        error: str = None,
    ):
        log = ActionLog(
            user_id=user_id,
            action_type=action,
            payload=payload,
            result=result,
            error_message=error,
        )
        self.db.add(log)
        await self.db.commit()

    async def validate_post(
        self,
        user_id: int,
        content: str,
        banned_phrases: str,
    ) -> tuple[bool, str]:
        """Full safety check. Returns (is_safe, reason)."""
        if self.contains_toxic_content(content):
            return False, "Contains toxic content"
        if self.contains_banned_phrases(content, banned_phrases):
            return False, "Contains banned phrase"
        if await self.is_duplicate(user_id, content):
            return False, "Duplicate content detected"
        if not await self.check_rate_limit(user_id, "post_published", POST_HOURLY_CAP):
            return False, "Hourly post cap reached"
        return True, "OK"
