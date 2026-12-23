"""Common enums and types for Nawayah Pydantic schemas."""

from __future__ import annotations

from enum import Enum
from typing import Literal


class Language(str, Enum):
    AR = "ar"
    EN = "en"


class Behavior(str, Enum):
    MOVEMENT = "movement"
    NUTRITION = "nutrition"
    SLEEP = "sleep"
    SMOKING_CESSATION = "smoking_cessation"


class ActionSize(str, Enum):
    VERY_SMALL = "very_small"
    SMALL = "small"
    MODERATE = "moderate"


class CommunicationChannel(str, Enum):
    IN_APP = "in_app"
    PUSH = "push"
    WHATSAPP = "whatsapp"
    SMS = "sms"


class DataSource(str, Enum):
    SELF_REPORT = "self_report"
    WEARABLE = "wearable"
    CALENDAR = "calendar"
    HEALTH_AGE = "health_age"


class BehaviorState(str, Enum):
    ONBOARDING = "onboarding"
    EXPLORING = "exploring"
    STARTING = "starting"
    MAINTAINING = "maintaining"
    STRUGGLING = "struggling"
    LAPSED = "lapsed"
    RECOVERING = "recovering"
    MAINTENANCE = "maintenance"
    CLINICAL_ESCALATION = "clinical_escalation"


class UserDecision(str, Enum):
    ACCEPT = "accept"
    MODIFY = "modify"
    DECLINE = "decline"


class BarrierType(str, Enum):
    TIME = "time"
    ENERGY = "energy"
    MOOD = "mood"
    TRAVEL = "travel"
    FAMILY_RESPONSIBILITY = "family_responsibility"
    OTHER = "other"
