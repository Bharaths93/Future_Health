"""Action library and Recommendation schemas."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

from services.api.app.schemas.common import ActionSize, Behavior, UserDecision


class ActionMinimumVersion(BaseModel):
    title_en: str
    title_ar: str
    duration_minutes: int


class ActionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    action_id: str
    behavior: Behavior
    title_en: str
    title_ar: str
    description_en: str
    description_ar: str
    minimum_version: ActionMinimumVersion
    behavior_change_techniques: List[str] = Field(default_factory=list)
    suitable_contexts: List[str] = Field(default_factory=list)
    suitable_barriers: List[str] = Field(default_factory=list)
    exclusions: List[str] = Field(default_factory=list)
    safety_flags: List[str] = Field(default_factory=list)
    duration_minutes: int
    size: ActionSize


class RecommendationSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    actions: List[ActionSchema]
    rule_id: str
    rationale_en: str
    rationale_ar: str
    user_decision: Optional[UserDecision] = None
    selected_action_id: Optional[str] = None
    modification_notes: Optional[str] = None
    created_at: str


class RecommendationDecisionRequest(BaseModel):
    decision: UserDecision
    selected_action_id: Optional[str] = None
    modification_notes: Optional[str] = None
