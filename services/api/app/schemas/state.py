"""Behavior State and State Transition schemas."""

from __future__ import annotations

from typing import Any, Dict, Optional
from pydantic import BaseModel, ConfigDict, Field

from services.api.app.schemas.common import BehaviorState


class BehaviorStateRecordSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    current_state: BehaviorState
    previous_state: Optional[BehaviorState] = None
    entered_at: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class StateTransitionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    from_state: BehaviorState
    to_state: BehaviorState
    trigger: str
    rule_id: str
    rationale_en: str
    rationale_ar: str
    inputs: Dict[str, Any] = Field(default_factory=dict)
    transitioned_at: str
