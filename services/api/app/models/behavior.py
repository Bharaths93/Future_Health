"""Behavior models: Goal, ActionModel, PlannedAction, ActionCompletion, BarrierReport, BehaviorEvent."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from services.api.app.models.base import Base, utc_now


class Goal(Base):
    """User defined behavioral goal."""

    __tablename__ = "goals"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    behavior: Mapped[str] = mapped_column(String(64))  # movement | nutrition | sleep | smoking_cessation
    description_en: Mapped[str] = mapped_column(String(256))
    description_ar: Mapped[str] = mapped_column(String(256))
    target_metric: Mapped[str] = mapped_column(String(64))
    target_value: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped[Any] = relationship("User", back_populates="goals")


class ActionModel(Base):
    """Atomic behavior change action definition from library."""

    __tablename__ = "actions"

    action_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    behavior: Mapped[str] = mapped_column(String(64), index=True)
    title_en: Mapped[str] = mapped_column(String(256))
    title_ar: Mapped[str] = mapped_column(String(256))
    description_en: Mapped[str] = mapped_column(Text)
    description_ar: Mapped[str] = mapped_column(Text)
    minimum_version: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    behavior_change_techniques: Mapped[List[str]] = mapped_column(JSON, default=list)
    suitable_contexts: Mapped[List[str]] = mapped_column(JSON, default=list)
    suitable_barriers: Mapped[List[str]] = mapped_column(JSON, default=list)
    exclusions: Mapped[List[str]] = mapped_column(JSON, default=list)
    safety_flags: Mapped[List[str]] = mapped_column(JSON, default=list)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=5)
    size: Mapped[str] = mapped_column(String(32), default="small")


class PlannedAction(Base):
    """Scheduled action instance for a user."""

    __tablename__ = "planned_actions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    action_id: Mapped[str] = mapped_column(String(64), ForeignKey("actions.action_id"), index=True)
    planned_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    status: Mapped[str] = mapped_column(String(32), default="pending")  # pending | completed | skipped | replaced
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class ActionCompletion(Base):
    """Log of user action execution or self-reported completion."""

    __tablename__ = "action_completions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    action_id: Mapped[str] = mapped_column(String(64), index=True)
    planned_action_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    user_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class BarrierReport(Base):
    """User-reported obstacle or barrier to behavior execution."""

    __tablename__ = "barrier_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    barrier_type: Mapped[str] = mapped_column(String(64))  # time | energy | mood | travel | family_responsibility | other
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class BehaviorEvent(Base):
    """Raw or pre-processed behavior events from wearable, self-report, or app sensors."""

    __tablename__ = "behavior_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    event_type: Mapped[str] = mapped_column(String(64), index=True)  # daily_metric | steps | sleep | session
    source: Mapped[str] = mapped_column(String(64))  # wearable | self_report | calendar | health_age
    payload: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped[Any] = relationship("User", back_populates="behavior_events")
