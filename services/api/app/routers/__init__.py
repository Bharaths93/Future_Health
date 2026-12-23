"""Export all API routers."""

from services.api.app.routers.user_router import router as user_router
from services.api.app.routers.action_router import router as action_router
from services.api.app.routers.recommendation_router import router as recommendation_router
from services.api.app.routers.state_router import router as state_router
from services.api.app.routers.event_router import router as event_router
from services.api.app.routers.recovery_router import router as recovery_router
from services.api.app.routers.metrics_router import router as metrics_router
from services.api.app.routers.coach_router import router as coach_router
from services.api.app.routers.demo_router import router as demo_router
from services.api.app.routers.audit_router import router as audit_router

__all__ = [
    "user_router",
    "action_router",
    "recommendation_router",
    "state_router",
    "event_router",
    "recovery_router",
    "metrics_router",
    "coach_router",
    "demo_router",
    "audit_router",
]
