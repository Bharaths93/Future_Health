"""Recovery and lapse management schemas."""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, ConfigDict

from services.api.app.schemas.common import BarrierType


class RecoveryEventSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    lapse_date: str
    recovery_date: Optional[str] = None
    time_to_recovery_hours: Optional[float] = None
    reason: Optional[BarrierType] = None
    comeback_action_id: Optional[str] = None
    comeback_completed: bool = False
    repeat_lapse_count: int = 0
    created_at: str


class RecoveryCheckinRequest(BaseModel):
    reason: BarrierType


class ComebackActionRequest(BaseModel):
    action_id: str
    completed: bool
    duration_minutes: Optional[int] = None
