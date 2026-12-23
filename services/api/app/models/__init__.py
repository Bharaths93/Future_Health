"""Export all 16 SQLAlchemy models and the Base class."""

from services.api.app.models.base import Base, utc_now
from services.api.app.models.user import User, Consent, BehaviorProfile
from services.api.app.models.behavior import (
    Goal,
    ActionModel,
    PlannedAction,
    ActionCompletion,
    BarrierReport,
    BehaviorEvent,
)
from services.api.app.models.recommendation import Recommendation
from services.api.app.models.state import BehaviorStateRecord, StateTransition
from services.api.app.models.coach import CoachMessage
from services.api.app.models.recovery import RecoveryEvent
from services.api.app.models.analytics import OutcomeSnapshot, AuditLogEntry

__all__ = [
    "Base",
    "utc_now",
    # 16 domain models:
    "User",
    "Consent",
    "BehaviorProfile",
    "Goal",
    "ActionModel",
    "PlannedAction",
    "ActionCompletion",
    "BarrierReport",
    "BehaviorEvent",
    "Recommendation",
    "BehaviorStateRecord",
    "StateTransition",
    "CoachMessage",
    "RecoveryEvent",
    "OutcomeSnapshot",
    "AuditLogEntry",
]
