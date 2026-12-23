"""Journey scrubber and demo timeline routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.demo import DemoTimeline, DemoTimelineStep
from services.api.app.services.demo_service import DemoService

router = APIRouter(prefix="/demo", tags=["Aisha Demo Journey Scrubber"])


@router.get("/scrubber", response_model=DemoTimeline)
async def get_demo_timeline(
    db: AsyncSession = Depends(get_db),
):
    """Retrieve complete 10-step Aisha journey scrubber timeline with computed metrics."""
    service = DemoService(db)
    return await service.get_timeline()


@router.get("/step/{step_number}", response_model=DemoTimelineStep)
async def get_demo_step(
    step_number: int,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve specific step details from Aisha's journey."""
    if not (1 <= step_number <= 10):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="step_number must be between 1 and 10",
        )
    service = DemoService(db)
    timeline = await service.get_timeline()
    for step in timeline.steps:
        if step.step_number == step_number:
            return step
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Step not found")
