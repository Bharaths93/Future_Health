"""User, Consent, BehaviorProfile, and Goal Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field

from services.api.app.schemas.common import (
    ActionSize,
    Behavior,
    CommunicationChannel,
    DataSource,
    Language,
)


class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    pseudonym_id: str
    preferred_language: Language
    display_name: str
    created_at: str
    updated_at: str


class CreateUserRequest(BaseModel):
    preferred_language: Language = Language.AR
    display_name: str = Field(..., min_length=1, max_length=128)


class ConsentSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    data_source: DataSource
    granted: bool
    purpose: str
    version: str
    granted_at: Optional[str] = None
    withdrawn_at: Optional[str] = None
    withdrawal_reason: Optional[str] = None


class SetConsentRequest(BaseModel):
    data_source: DataSource
    granted: bool


class ContextFields(BaseModel):
    work_shifts: Optional[str] = None
    caregiving: Optional[bool] = None
    mobility_needs: Optional[str] = None
    travel: Optional[str] = None
    weather_sensitivity: Optional[bool] = None
    access_constraints: Optional[List[str]] = None


class BehaviorProfileSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    primary_behavior: Behavior
    action_size: ActionSize
    communication_channel: CommunicationChannel
    communication_tone: str
    context_fields: ContextFields
    barriers: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    created_at: str
    updated_at: str


class CreateProfileRequest(BaseModel):
    primary_behavior: Behavior = Behavior.MOVEMENT
    action_size: ActionSize = ActionSize.SMALL
    communication_channel: CommunicationChannel = CommunicationChannel.IN_APP
    communication_tone: Optional[str] = "empathetic"
    context_fields: Optional[ContextFields] = None
    barriers: Optional[List[str]] = Field(default_factory=list)
    constraints: Optional[List[str]] = Field(default_factory=list)


class GoalSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    behavior: Behavior
    description_en: str
    description_ar: str
    target_metric: str
    target_value: float
    created_at: str


class CreateGoalRequest(BaseModel):
    behavior: Behavior
    description_en: str
    description_ar: str
    target_metric: str
    target_value: float
