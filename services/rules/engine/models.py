"""Rule schema and evaluation result models."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class Condition(BaseModel):
    """Atomic condition for rule evaluation."""
    field: str
    operator: str  # '<', '<=', '>', '>=', '==', '!=', 'in', 'contains'
    value: Any


class RuleAction(BaseModel):
    """Effect to apply when a rule triggers."""
    action_type: str  # 'transition_state', 'resize_action', 'reschedule', 'alert'
    target_state: Optional[str] = None
    target_size: Optional[str] = None
    timing_adjustment: Optional[str] = None
    details: Dict[str, Any] = Field(default_factory=dict)


class RuleDefinition(BaseModel):
    """Complete specification of a JITAI adaptation rule."""
    id: str
    name_en: str
    name_ar: str
    description_en: str
    description_ar: str
    priority: int = 10
    from_states: List[str] = Field(default_factory=lambda: ["*"])
    conditions: List[Condition] = Field(default_factory=list)
    actions: List[RuleAction] = Field(default_factory=list)
    rationale_en: str
    rationale_ar: str


class TransitionResult(BaseModel):
    """Output from state machine evaluation."""
    triggered: bool = False
    rule_id: Optional[str] = None
    from_state: str
    to_state: str
    rationale_en: Optional[str] = None
    rationale_ar: Optional[str] = None
    applied_actions: List[RuleAction] = Field(default_factory=list)
    inputs: Dict[str, Any] = Field(default_factory=dict)
