"""Coach messaging schemas."""

from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

from services.api.app.schemas.action import ActionSchema
from services.api.app.schemas.common import Language


class CoachMessageMetadata(BaseModel):
    model_version: Optional[str] = None
    action_candidates: Optional[List[ActionSchema]] = None
    guardrails_active: Optional[bool] = None
    is_fallback: Optional[bool] = None
    is_escalation: Optional[bool] = None


class CoachMessageSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    role: str  # 'user' | 'assistant' | 'system'
    content: str
    language: Language
    metadata: CoachMessageMetadata = Field(default_factory=CoachMessageMetadata)
    created_at: str


class CoachMessageRequest(BaseModel):
    content: str = Field(..., min_length=1)
    language: Language = Language.AR
