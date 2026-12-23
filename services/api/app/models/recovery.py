"""Recovery event model."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any, Optional
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from services.api.app.models.base import Base, utc_now


class RecoveryEvent(Base):
    """Behavior lapse and comeback event tracking."""

    __tablename__ = "recovery_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    lapse_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    recovery_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    time_to_recovery_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    reason: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)  # BarrierType
    comeback_action_id: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    comeback_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    repeat_lapse_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    user: Mapped[Any] = relationship("User", back_populates="recovery_events")
