"""JITAI Behavior state and transition models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Dict, Optional
from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from services.api.app.models.base import Base, utc_now


class BehaviorStateRecord(Base):
    """Current behavior state of a user in the state engine."""

    __tablename__ = "behavior_state_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    current_state: Mapped[str] = mapped_column(String(64), default="onboarding")
    previous_state: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    metadata_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)

    user: Mapped[Any] = relationship("User", back_populates="state_records")


class StateTransition(Base):
    """Auditable log of state transitions with rationale, rule triggering, and input parameters."""

    __tablename__ = "state_transitions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    from_state: Mapped[str] = mapped_column(String(64))
    to_state: Mapped[str] = mapped_column(String(64))
    trigger: Mapped[str] = mapped_column(String(128))
    rule_id: Mapped[str] = mapped_column(String(64), index=True)
    rationale_en: Mapped[str] = mapped_column(Text)
    rationale_ar: Mapped[str] = mapped_column(Text)
    inputs: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict)
    transitioned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped[Any] = relationship("User", back_populates="state_transitions")
