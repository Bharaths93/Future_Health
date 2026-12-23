"""Dashboard metrics API routes."""

from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.metrics import BehaviorTrendPoint, DashboardMetrics
from services.api.app.services.metrics_service import MetricsService

router = APIRouter(prefix="/metrics", tags=["Dashboard Metrics"])


@router.get("/{user_id}", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve computed dashboard metrics dynamically from real event data (Rule 12)."""
    service = MetricsService(db)
    metrics = await service.compute_dashboard_metrics(user_id)
    return metrics


@router.get("/{user_id}/trend", response_model=List[BehaviorTrendPoint])
async def get_behavior_trend(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve daily behavior trend data points."""
    service = MetricsService(db)
    metrics = await service.compute_dashboard_metrics(user_id)
    return metrics.behavior_trend
