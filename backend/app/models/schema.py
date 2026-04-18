from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    agent_profile = relationship("AgentProfile", back_populates="user", uselist=False)
    social_accounts = relationship("SocialAccount", back_populates="user")
    topic_candidates = relationship("TopicCandidate", back_populates="user")
    content_drafts = relationship("ContentDraft", back_populates="user")
    action_logs = relationship("ActionLog", back_populates="user")


class SocialAccount(Base):
    __tablename__ = "social_accounts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String, default="X")
    username = Column(String)
    x_user_id = Column(String)
    auth_token_data = Column(JSON)  # Stores encrypted access + refresh tokens
    connected_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="social_accounts")


class AgentProfile(Base):
    __tablename__ = "agent_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    niche = Column(String, nullable=False)
    sub_niche = Column(String)
    audience_description = Column(Text)
    tone = Column(String, default="direct_insightful")
    posting_mode = Column(String, default="draft_only")  # draft_only | auto_post_manual_reply | full_auto
    reply_mode = Column(String, default="draft_only")
    cadence_minutes = Column(Integer, default=120)
    emojis_allowed = Column(Boolean, default=False)
    banned_phrases = Column(Text, default="")
    autonomy_level = Column(String, default="low")
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="agent_profile")


class TopicCandidate(Base):
    __tablename__ = "topic_candidates"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    source = Column(String, default="X_Search")
    title_or_topic = Column(String, nullable=False)
    raw_context = Column(Text)
    score = Column(Float, default=50.0)
    status = Column(String, default="pending")  # pending | used | skipped
    discovered_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="topic_candidates")
    content_drafts = relationship("ContentDraft", back_populates="topic_candidate")


class ContentDraft(Base):
    __tablename__ = "content_drafts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(String, nullable=False)  # post | reply
    topic_candidate_id = Column(Integer, ForeignKey("topic_candidates.id"), nullable=True)
    reply_target_id = Column(Integer, ForeignKey("reply_targets.id"), nullable=True)
    content = Column(Text, nullable=False)
    variant_label = Column(String)
    quality_score = Column(Float, default=0.0)
    status = Column(String, default="draft")  # draft | approved | published | rejected
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="content_drafts")
    topic_candidate = relationship("TopicCandidate", back_populates="content_drafts")


class ReplyTarget(Base):
    __tablename__ = "reply_targets"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    target_post_id = Column(String, nullable=False)  # X post ID
    target_author = Column(String)
    target_text = Column(Text)
    relevance_score = Column(Float, default=0.0)
    status = Column(String, default="pending")  # pending | replied | skipped
    discovered_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User")


class ActionLog(Base):
    __tablename__ = "action_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    action_type = Column(String, nullable=False)  # post_generated | safety_block | published | reply_sent
    payload = Column(JSON)
    result = Column(String)  # success | failed | skipped
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="action_logs")
