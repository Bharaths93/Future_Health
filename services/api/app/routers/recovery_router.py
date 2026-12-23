"""Lapse detection and comeback recovery routes."""

from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.recovery import (
    ComebackActionRequest,
    RecoveryCheckinRequest,
    RecoveryEventSchema,
)
from services.api.app.services.recovery_service import RecoveryService

router = APIRouter(prefix="/recovery", tags=["Lapse & Recovery Protocol"])


@router.get("/{user_id}/status", response_model=Optional[RecoveryEventSchema])
async def check_lapse_status(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Check for lapse from 5 consecutive missed days (NOT app opens)."""
    service = RecoveryService(db)
    event = await service.check_for_lapse(user_id)
    await db.commit()
    if not event:
        return None

    return RecoveryEventSchema(
        id=event.id,
        user_id=event.user_id,
        lapse_date=event.lapse_date.isoformat(),
        recovery_date=event.recovery_date.isoformat() if event.recovery_date else None,
        time_to_recovery_hours=event.time_to_recovery_hours,
        reason=event.reason,
        comeback_action_id=event.comeback_action_id,
        comeback_completed=event.comeback_completed,
        repeat_lapse_count=event.repeat_lapse_count,
        created_at=event.created_at.isoformat(),
    )


@router.post("/{user_id}/checkin", response_model=RecoveryEventSchema)
async def recovery_checkin(
    user_id: str,
    request: RecoveryCheckinRequest,
    db: AsyncSession = Depends(get_db),
):
    """Submit recovery check-in barrier reason and receive comeback action proposal."""
    service = RecoveryService(db)
    event = await service.record_recovery_checkin(user_id, request.reason)
    await db.commit()
    await db.refresh(event)

    return RecoveryEventSchema(
        id=event.id,
        user_id=event.user_id,
        lapse_date=event.lapse_date.isoformat(),
        recovery_date=event.recovery_date.isoformat() if event.recovery_date else None,
        time_to_recovery_hours=event.time_to_recovery_hours,
        reason=event.reason,
        comeback_action_id=event.comeback_action_id,
        comeback_completed=event.comeback_completed,
        repeat_lapse_count=event.repeat_lapse_count,
        created_at=event.created_at.isoformat(),
    )


@router.post("/{user_id}/comeback", response_model=RecoveryEventSchema)
async def complete_comeback(
    user_id: str,
    request: ComebackActionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Complete 5-minute comeback action and transition to maintaining."""
    service = RecoveryService(db)
    event = await service.complete_comeback_action(
        user_id=user_id,
        action_id=request.action_id,
        completed=request.completed,
        duration_minutes=request.duration_minutes,
    )
    await db.commit()
    await db.refresh(event)

    return RecoveryEventSchema(
        id=event.id,
        user_id=event.user_id,
        lapse_date=event.lapse_date.isoformat(),
        recovery_date=event.recovery_date.isoformat() if event.recovery_date else None,
        time_to_recovery_hours=event.time_to_recovery_hours,
        reason=event.reason,
        comeback_action_id=event.comeback_action_id,
        comeback_completed=event.comeback_completed,
        repeat_lapse_count=event.repeat_lapse_count,
        created_at=event.created_at.isoformat(),
    )
