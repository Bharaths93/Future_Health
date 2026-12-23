"""Dashboard and outcome analytics schemas."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class BehaviorTrendPoint(BaseModel):
    date: str
    steps: Optional[int] = None
    active_minutes: Optional[int] = None
    sleep_hours: Optional[float] = None
    sleep_regularity: Optional[float] = None
    smoke_free: Optional[bool] = None


class DashboardMetrics(BaseModel):
    persistence_4w: float = 0.0
    persistence_8w: float = 0.0
    persistence_12w: float = 0.0
    completion_adjusted_adherence: float = 0.0
    lapse_count: int = 0
    lapse_recovery_rate: float = 0.0
    median_time_to_recovery_hours: float = 0.0
    behavior_trend: List[BehaviorTrendPoint] = Field(default_factory=list)
    retention: float = 0.0
    notification_acceptance_rate: float = 0.0
    best_streak_days: int = 0
    current_streak_days: int = 0
    total_completions: int = 0


class OutcomeSnapshotSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    snapshot_type: str  # 'user' | 'cohort'
    metrics: DashboardMetrics
    period_start: str
    period_end: str
    is_synthetic: bool
    created_at: str
