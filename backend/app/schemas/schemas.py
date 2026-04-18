from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─── Auth ────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str


# ─── Agent Profile ───────────────────────────────────────────────────────────

class AgentProfileCreate(BaseModel):
    niche: str
    sub_niche: Optional[str] = ""
    audience_description: Optional[str] = ""
    tone: str = "direct_insightful"
    posting_mode: str = "draft_only"
    reply_mode: str = "draft_only"
    cadence_minutes: int = 120
    emojis_allowed: bool = False
    banned_phrases: Optional[str] = ""
    autonomy_level: str = "low"

class AgentProfileOut(AgentProfileCreate):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Topics ──────────────────────────────────────────────────────────────────

class TopicOut(BaseModel):
    id: int
    title_or_topic: str
    raw_context: str
    score: float
    status: str
    discovered_at: datetime

    class Config:
        from_attributes = True


# ─── Drafts ──────────────────────────────────────────────────────────────────

class DraftOut(BaseModel):
    id: int
    type: str
    content: str
    variant_label: Optional[str]
    quality_score: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Action Logs ─────────────────────────────────────────────────────────────

class ActionLogOut(BaseModel):
    id: int
    action_type: str
    payload: Optional[dict]
    result: str
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
