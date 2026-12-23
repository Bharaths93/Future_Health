"""Behavior state and transition audit routes."""

from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.state import (
    BehaviorStateRecordSchema,
    StateTransitionSchema,
)
from services.api.app.services.state_service import StateService

router = APIRouter(prefix="/states", tags=["JITAI Behavior States"])


@router.get("/{user_id}", response_model=BehaviorStateRecordSchema)
async def get_current_state(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get current active behavioral state for user."""
    service = StateService(db)
    record = await service.get_current_state_record(user_id)
    return BehaviorStateRecordSchema(
        id=record.id,
        user_id=record.user_id,
        current_state=record.current_state,
        previous_state=record.previous_state,
        entered_at=record.entered_at.isoformat(),
        metadata=record.metadata_json or {},
    )


@router.get("/{user_id}/transitions", response_model=List[StateTransitionSchema])
async def get_state_transitions(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Audit log of all behavioral transitions with rationale, rule_id, and inputs."""
    service = StateService(db)
    transitions = await service.get_transitions(user_id)
    return [
        StateTransitionSchema(
            id=t.id,
            user_id=t.user_id,
            from_state=t.from_state,
            to_state=t.to_state,
            trigger=t.trigger,
            rule_id=t.rule_id,
            rationale_en=t.rationale_en,
            rationale_ar=t.rationale_ar,
            inputs=t.inputs or {},
            transitioned_at=t.transitioned_at.isoformat(),
        )
        for t in transitions
    ]
