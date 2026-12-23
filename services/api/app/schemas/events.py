"""Event ingestion and logging schemas."""

from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

from services.api.app.schemas.common import BarrierType


class IngestEventRequest(BaseModel):
    event_type: str = Field(..., description="e.g. daily_metric, steps, sleep, activity")
    source: str = Field(..., description="wearable | self_report | calendar | health_age")
    payload: Dict[str, Any] = Field(default_factory=dict)
    occurred_at: Optional[str] = None


class LogCompletionRequest(BaseModel):
    planned_action_id: str
    completed: bool = True
    duration_minutes: Optional[int] = None
    user_feedback: Optional[str] = None


class ReportBarrierRequest(BaseModel):
    barrier_type: BarrierType
    description: Optional[str] = None
