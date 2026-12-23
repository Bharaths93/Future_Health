"""Journey scrubber and demo timeline schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from services.api.app.schemas.coach import CoachMessageSchema
from services.api.app.schemas.common import BehaviorState
from services.api.app.schemas.metrics import BehaviorTrendPoint, DashboardMetrics
from services.api.app.schemas.state import StateTransitionSchema
from services.api.app.schemas.user import UserSchema


class WhyPanelContent(BaseModel):
    summary_en: str
    summary_ar: str
    rule_id: str
    rule_name_en: str
    rule_name_ar: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    thresholds: Dict[str, Any] = Field(default_factory=dict)
    technical_detail: str


class DemoTimelineStep(BaseModel):
    step_number: int
    week: str
    day: int
    title_en: str
    title_ar: str
    description_en: str
    description_ar: str
    ember_state: BehaviorState
    metrics: DashboardMetrics
    coach_message: Optional[CoachMessageSchema] = None
    state_transitions: List[StateTransitionSchema] = Field(default_factory=list)
    why_content: Optional[WhyPanelContent] = None
    behavior_trend: List[BehaviorTrendPoint] = Field(default_factory=list)


class DemoTimeline(BaseModel):
    user: UserSchema
    steps: List[DemoTimelineStep]
    total_duration_seconds: int = 120
