"""Event ingestion and behavioral tracking service."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.behavior import (
    ActionCompletion,
    BarrierReport,
    BehaviorEvent,
)
from services.api.app.schemas.common import BarrierType, DataSource
from services.api.app.schemas.events import (
    IngestEventRequest,
    LogCompletionRequest,
    ReportBarrierRequest,
)
from services.api.app.services.audit_service import AuditService
from services.api.app.services.consent_service import ConsentService
from services.api.app.services.recovery_service import RecoveryService


class EventService:
    """Ingests sensor and behavioral events with strict service-level consent enforcement."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.consent_service = ConsentService(db)
        self.audit_service = AuditService(db)
        self.recovery_service = RecoveryService(db)

    async def ingest_event(
        self,
        user_id: str,
        request: IngestEventRequest,
    ) -> BehaviorEvent:
        """Ingest event after enforcing consent for the specified data source."""
        # Enforce consent at the service layer
        await self.consent_service.enforce_consent(
            user_id=user_id,
            data_source=request.source,
            purpose=f"Ingestion of {request.event_type} events",
            actor=f"user:{user_id}",
        )

        occurred_at = (
            datetime.fromisoformat(request.occurred_at)
            if request.occurred_at
            else utc_now()
        )

        event = BehaviorEvent(
            user_id=user_id,
            event_type=request.event_type,
            source=request.source,
            payload=request.payload,
            occurred_at=occurred_at,
            created_at=utc_now(),
        )
        self.db.add(event)
        await self.db.flush()

        # Check lapse trigger if event indicates missed or low activity
        if request.event_type != "app_open":
            await self.recovery_service.check_for_lapse(user_id)

        return event

    async def log_completion(
        self,
        user_id: str,
        request: LogCompletionRequest,
    ) -> ActionCompletion:
        """Log self-reported action completion with consent check on self_report."""
        await self.consent_service.enforce_consent(
            user_id=user_id,
            data_source=DataSource.SELF_REPORT.value,
            purpose="Action completion tracking",
            actor=f"user:{user_id}",
        )

        now = utc_now()
        completion = ActionCompletion(
            user_id=user_id,
            action_id=request.planned_action_id,
            planned_action_id=request.planned_action_id,
            completed=request.completed,
            completed_at=now,
            duration_minutes=request.duration_minutes,
            user_feedback=request.user_feedback,
            created_at=now,
        )
        self.db.add(completion)

        # Also register a behavior event for metrics consistency
        event = BehaviorEvent(
            user_id=user_id,
            event_type="action_completed",
            source=DataSource.SELF_REPORT.value,
            payload={
                "action_id": request.planned_action_id,
                "completed": request.completed,
                "duration_minutes": request.duration_minutes or 10,
            },
            occurred_at=now,
            created_at=now,
        )
        self.db.add(event)
        await self.db.flush()

        return completion

    async def report_barrier(
        self,
        user_id: str,
        request: ReportBarrierRequest,
    ) -> BarrierReport:
        """Store reported barrier."""
        now = utc_now()
        report = BarrierReport(
            user_id=user_id,
            barrier_type=request.barrier_type.value,
            description=request.description,
            reported_at=now,
        )
        self.db.add(report)
        await self.db.flush()

        await self.audit_service.log(
            actor=f"user:{user_id}",
            action="barrier_reported",
            resource=f"barrier:{request.barrier_type.value}",
            user_id=user_id,
            details={"barrier_type": request.barrier_type.value, "description": request.description},
        )
        return report

    async def get_events(
        self,
        user_id: str,
        limit: int = 100,
    ) -> List[BehaviorEvent]:
        """Fetch chronological behavior events for a user."""
        query = (
            select(BehaviorEvent)
            .where(BehaviorEvent.user_id == user_id)
            .order_by(BehaviorEvent.occurred_at.asc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())
