"""Export all Pydantic schemas mirroring types.ts contract."""

from services.api.app.schemas.common import (
    ActionSize,
    BarrierType,
    Behavior,
    BehaviorState,
    CommunicationChannel,
    DataSource,
    Language,
    UserDecision,
)
from services.api.app.schemas.user import (
    BehaviorProfileSchema,
    ConsentSchema,
    ContextFields,
    CreateGoalRequest,
    CreateProfileRequest,
    CreateUserRequest,
    GoalSchema,
    SetConsentRequest,
    UserSchema,
)
from services.api.app.schemas.action import (
    ActionMinimumVersion,
    ActionSchema,
    RecommendationDecisionRequest,
    RecommendationSchema,
)
from services.api.app.schemas.state import (
    BehaviorStateRecordSchema,
    StateTransitionSchema,
)
from services.api.app.schemas.coach import (
    CoachMessageMetadata,
    CoachMessageRequest,
    CoachMessageSchema,
)
from services.api.app.schemas.recovery import (
    ComebackActionRequest,
    RecoveryCheckinRequest,
    RecoveryEventSchema,
)
from services.api.app.schemas.events import (
    IngestEventRequest,
    LogCompletionRequest,
    ReportBarrierRequest,
)
from services.api.app.schemas.metrics import (
    BehaviorTrendPoint,
    DashboardMetrics,
    OutcomeSnapshotSchema,
)
from services.api.app.schemas.demo import (
    DemoTimeline,
    DemoTimelineStep,
    WhyPanelContent,
)
from services.api.app.schemas.audit import AuditLogEntrySchema

__all__ = [
    # Enums
    "Language",
    "Behavior",
    "ActionSize",
    "CommunicationChannel",
    "DataSource",
    "BehaviorState",
    "UserDecision",
    "BarrierType",
    # User / Consent / Profile / Goal
    "UserSchema",
    "CreateUserRequest",
    "ConsentSchema",
    "SetConsentRequest",
    "ContextFields",
    "BehaviorProfileSchema",
    "CreateProfileRequest",
    "GoalSchema",
    "CreateGoalRequest",
    # Action / Recommendation
    "ActionMinimumVersion",
    "ActionSchema",
    "RecommendationSchema",
    "RecommendationDecisionRequest",
    # State
    "BehaviorStateRecordSchema",
    "StateTransitionSchema",
    # Coach
    "CoachMessageMetadata",
    "CoachMessageSchema",
    "CoachMessageRequest",
    # Recovery
    "RecoveryEventSchema",
    "RecoveryCheckinRequest",
    "ComebackActionRequest",
    # Events
    "IngestEventRequest",
    "LogCompletionRequest",
    "ReportBarrierRequest",
    # Metrics
    "BehaviorTrendPoint",
    "DashboardMetrics",
    "OutcomeSnapshotSchema",
    # Demo
    "WhyPanelContent",
    "DemoTimelineStep",
    "DemoTimeline",
    # Audit
    "AuditLogEntrySchema",
]
