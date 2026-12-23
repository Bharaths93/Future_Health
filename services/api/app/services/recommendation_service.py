"""Recommendation generation and decision tracking service."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.behavior import PlannedAction
from services.api.app.models.recommendation import Recommendation
from services.api.app.schemas.action import ActionSchema, RecommendationDecisionRequest
from services.api.app.services.action_service import ActionService
from services.api.app.services.audit_service import AuditService
from services.api.app.services.exceptions import EntityNotFoundError


class RecommendationService:
    """Creates adaptive recommendations and processes user decisions."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.action_service = ActionService(db)
        self.audit_service = AuditService(db)

    async def create_recommendation(
        self,
        user_id: str,
        actions: List[Dict[str, Any]],
        rule_id: str,
        rationale_en: str,
        rationale_ar: str,
    ) -> Recommendation:
        """Create and store recommendation record."""
        rec = Recommendation(
            id=str(uuid.uuid4()),
            user_id=user_id,
            actions=actions,
            rule_id=rule_id,
            rationale_en=rationale_en,
            rationale_ar=rationale_ar,
            user_decision=None,
            selected_action_id=None,
            modification_notes=None,
            created_at=utc_now(),
        )
        self.db.add(rec)
        await self.db.flush()

        await self.audit_service.log(
            actor="rules_engine",
            action="recommendation_generated",
            resource=f"recommendation:{rec.id}",
            user_id=user_id,
            details={"rule_id": rule_id, "action_count": len(actions)},
        )
        return rec

    async def get_recommendation(self, recommendation_id: str) -> Recommendation:
        """Fetch recommendation by ID or raise EntityNotFoundError."""
        rec = await self.db.get(Recommendation, recommendation_id)
        if not rec:
            raise EntityNotFoundError("Recommendation", recommendation_id)
        return rec

    async def get_latest_recommendation(self, user_id: str) -> Optional[Recommendation]:
        """Fetch the most recent recommendation for a user."""
        query = (
            select(Recommendation)
            .where(Recommendation.user_id == user_id)
            .order_by(Recommendation.created_at.desc())
        )
        result = await self.db.execute(query)
        return result.scalars().first()

    async def submit_decision(
        self,
        recommendation_id: str,
        request: RecommendationDecisionRequest,
    ) -> Recommendation:
        """Record user response (accept, modify, decline) to a recommendation."""
        rec = await self.get_recommendation(recommendation_id)
        rec.user_decision = request.decision.value
        rec.selected_action_id = request.selected_action_id
        rec.modification_notes = request.modification_notes

        # If accepted or modified, schedule planned action
        if request.decision.value in ("accept", "modify") and request.selected_action_id:
            planned = PlannedAction(
                user_id=rec.user_id,
                action_id=request.selected_action_id,
                planned_date=utc_now(),
                status="pending",
                created_at=utc_now(),
            )
            self.db.add(planned)

        await self.db.flush()

        await self.audit_service.log(
            actor=f"user:{rec.user_id}",
            action="recommendation_decision",
            resource=f"recommendation:{rec.id}",
            user_id=rec.user_id,
            details={
                "decision": request.decision.value,
                "selected_action_id": request.selected_action_id,
                "modification_notes": request.modification_notes,
            },
        )
        return rec
