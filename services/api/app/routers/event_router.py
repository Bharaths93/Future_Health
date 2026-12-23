"""Event ingestion, completion logging, and barrier reporting routes."""

from __future__ import annotations

from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.events import (
    IngestEventRequest,
    LogCompletionRequest,
    ReportBarrierRequest,
)
from services.api.app.services.event_service import EventService
from services.api.app.services.exceptions import ConsentRequiredError

router = APIRouter(tags=["Events & Completion"])


@router.post("/events/{user_id}", status_code=status.HTTP_201_CREATED)
async def ingest_event(
    user_id: str,
    request: IngestEventRequest,
    db: AsyncSession = Depends(get_db),
):
    """Ingest behavior/sensor event. Enforces consent check on data_source."""
    service = EventService(db)
    try:
        event = await service.ingest_event(user_id, request)
        await db.commit()
        return {
            "id": event.id,
            "event_type": event.event_type,
            "source": event.source,
            "occurred_at": event.occurred_at.isoformat(),
            "status": "ingested",
        }
    except ConsentRequiredError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "consent_required", "message": e.message, "data_source": e.data_source},
        )


@router.post("/completions/{user_id}", status_code=status.HTTP_201_CREATED)
async def log_completion(
    user_id: str,
    request: LogCompletionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Log action execution or self-reported completion."""
    service = EventService(db)
    try:
        completion = await service.log_completion(user_id, request)
        await db.commit()
        return {
            "id": completion.id,
            "action_id": completion.action_id,
            "completed": completion.completed,
            "completed_at": completion.completed_at.isoformat(),
        }
    except ConsentRequiredError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "consent_required", "message": e.message, "data_source": e.data_source},
        )


@router.post("/barriers/{user_id}", status_code=status.HTTP_201_CREATED)
async def report_barrier(
    user_id: str,
    request: ReportBarrierRequest,
    db: AsyncSession = Depends(get_db),
):
    """Report obstacle or barrier."""
    service = EventService(db)
    report = await service.report_barrier(user_id, request)
    await db.commit()
    return {
        "id": report.id,
        "barrier_type": report.barrier_type,
        "reported_at": report.reported_at.isoformat(),
    }


@router.get("/events/{user_id}", response_model=List[Dict[str, Any]])
async def get_events(
    user_id: str,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """Fetch recent behavior events for user."""
    service = EventService(db)
    events = await service.get_events(user_id, limit)
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "source": e.source,
            "payload": e.payload,
            "occurred_at": e.occurred_at.isoformat(),
        }
        for e in events
    ]
