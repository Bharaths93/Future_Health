"""User, Consent, and BehaviorProfile models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import Boolean, DateTime, ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from services.api.app.models.base import Base, utc_now


class User(Base):
    """Core user record."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    pseudonym_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    preferred_language: Mapped[str] = mapped_column(String(10), default="ar")  # 'ar' | 'en'
    display_name: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # Relationships
    consents: Mapped[List[Consent]] = relationship("Consent", back_populates="user", cascade="all, delete-orphan")
    profile: Mapped[Optional[BehaviorProfile]] = relationship("BehaviorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    goals: Mapped[List[Any]] = relationship("Goal", back_populates="user", cascade="all, delete-orphan")
    recommendations: Mapped[List[Any]] = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")
    state_records: Mapped[List[Any]] = relationship("BehaviorStateRecord", back_populates="user", cascade="all, delete-orphan")
    state_transitions: Mapped[List[Any]] = relationship("StateTransition", back_populates="user", cascade="all, delete-orphan")
    coach_messages: Mapped[List[Any]] = relationship("CoachMessage", back_populates="user", cascade="all, delete-orphan")
    recovery_events: Mapped[List[Any]] = relationship("RecoveryEvent", back_populates="user", cascade="all, delete-orphan")
    outcome_snapshots: Mapped[List[Any]] = relationship("OutcomeSnapshot", back_populates="user", cascade="all, delete-orphan")
    behavior_events: Mapped[List[Any]] = relationship("BehaviorEvent", back_populates="user", cascade="all, delete-orphan")


class Consent(Base):
    """User data source consent record."""

    __tablename__ = "consents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    data_source: Mapped[str] = mapped_column(String(64))  # 'self_report' | 'wearable' | 'calendar' | 'health_age'
    granted: Mapped[bool] = mapped_column(Boolean, default=False)
    purpose: Mapped[str] = mapped_column(String(256), default="Behavior adaptation and progress tracking")
    version: Mapped[str] = mapped_column(String(32), default="v1.0")
    granted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    withdrawn_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    withdrawal_reason: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)

    user: Mapped[User] = relationship("User", back_populates="consents")


class BehaviorProfile(Base):
    """User behavioral attributes, preferences, and context constraints."""

    __tablename__ = "behavior_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True)
    primary_behavior: Mapped[str] = mapped_column(String(64), default="movement")
    action_size: Mapped[str] = mapped_column(String(32), default="small")  # very_small | small | moderate
    communication_channel: Mapped[str] = mapped_column(String(32), default="in_app")  # in_app | push | whatsapp | sms
    communication_tone: Mapped[str] = mapped_column(String(64), default="empathetic")
    context_fields: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    barriers: Mapped[List[str]] = mapped_column(JSON, default=list)
    constraints: Mapped[List[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    user: Mapped[User] = relationship("User", back_populates="profile")
