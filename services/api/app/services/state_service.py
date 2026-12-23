"""Behavior state tracking and transition logging service."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.state import BehaviorStateRecord, StateTransition
from services.api.app.schemas.common import BehaviorState
from services.api.app.services.audit_service import AuditService


class StateService:
    """Manages behavior states and audits state transitions."""

    VALID_STATES = {s.value for s in BehaviorState}

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit_service = AuditService(db)

    async def get_current_state_record(self, user_id: str) -> BehaviorStateRecord:
        """Fetch or initialize the current behavior state record for a user."""
        query = (
            select(BehaviorStateRecord)
            .where(BehaviorStateRecord.user_id == user_id)
            .order_by(BehaviorStateRecord.entered_at.desc())
        )
        result = await self.db.execute(query)
        record = result.scalars().first()

        if not record:
            record = BehaviorStateRecord(
                user_id=user_id,
                current_state=BehaviorState.ONBOARDING.value,
                previous_state=None,
                entered_at=utc_now(),
                metadata_json={},
            )
            self.db.add(record)
            await self.db.flush()

        return record

    async def get_current_state(self, user_id: str) -> str:
        """Return the current behavior state string."""
        record = await self.get_current_state_record(user_id)
        return record.current_state

    async def transition_state(
        self,
        user_id: str,
        to_state: str,
        trigger: str,
        rule_id: str,
        rationale_en: str,
        rationale_ar: str,
        inputs: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> StateTransition:
        """Execute and fully log state transition with rule, rationale, and inputs."""
        current_record = await self.get_current_state_record(user_id)
        from_state = current_record.current_state
        now = utc_now()
        inputs_payload = inputs or {}

        # Record transition audit history
        transition = StateTransition(
            user_id=user_id,
            from_state=from_state,
            to_state=to_state,
            trigger=trigger,
            rule_id=rule_id,
            rationale_en=rationale_en,
            rationale_ar=rationale_ar,
            inputs=inputs_payload,
            transitioned_at=now,
        )
        self.db.add(transition)

        # Update current active state
        current_record.previous_state = from_state
        current_record.current_state = to_state
        current_record.entered_at = now
        if metadata:
            current_record.metadata_json = metadata

        await self.db.flush()

        # Audit logging
        await self.audit_service.log(
            actor="rules_engine",
            action="state_transition",
            resource=f"user_state:{user_id}",
            user_id=user_id,
            details={
                "from_state": from_state,
                "to_state": to_state,
                "trigger": trigger,
                "rule_id": rule_id,
                "rationale_en": rationale_en,
            },
        )

        return transition

    async def get_transitions(self, user_id: str) -> List[StateTransition]:
        """Fetch chronological state transition logs for a user."""
        query = (
            select(StateTransition)
            .where(StateTransition.user_id == user_id)
            .order_by(StateTransition.transitioned_at.asc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())
