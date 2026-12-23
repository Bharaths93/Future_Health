"""Recommendation and decision routes."""

from __future__ import annotations

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.action import (
    ActionSchema,
    RecommendationDecisionRequest,
    RecommendationSchema,
)
from services.api.app.services.exceptions import EntityNotFoundError
from services.api.app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/latest", response_model=Optional[RecommendationSchema])
async def get_latest_recommendation(
    user_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve the latest active recommendation for a user."""
    service = RecommendationService(db)
    rec = await service.get_latest_recommendation(user_id)
    if not rec:
        return None

    return RecommendationSchema(
        id=rec.id,
        user_id=rec.user_id,
        actions=[ActionSchema.model_validate(a) for a in rec.actions],
        rule_id=rec.rule_id,
        rationale_en=rec.rationale_en,
        rationale_ar=rec.rationale_ar,
        user_decision=rec.user_decision,
        selected_action_id=rec.selected_action_id,
        modification_notes=rec.modification_notes,
        created_at=rec.created_at.isoformat(),
    )


@router.get("/{recommendation_id}", response_model=RecommendationSchema)
async def get_recommendation(
    recommendation_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve recommendation by ID."""
    service = RecommendationService(db)
    try:
        rec = await service.get_recommendation(recommendation_id)
        return RecommendationSchema(
            id=rec.id,
            user_id=rec.user_id,
            actions=[ActionSchema.model_validate(a) for a in rec.actions],
            rule_id=rec.rule_id,
            rationale_en=rec.rationale_en,
            rationale_ar=rec.rationale_ar,
            user_decision=rec.user_decision,
            selected_action_id=rec.selected_action_id,
            modification_notes=rec.modification_notes,
            created_at=rec.created_at.isoformat(),
        )
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.post("/{recommendation_id}/decision", response_model=RecommendationSchema)
async def submit_decision(
    recommendation_id: str,
    request: RecommendationDecisionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Submit user decision (accept, modify, decline) on a recommendation."""
    service = RecommendationService(db)
    try:
        rec = await service.submit_decision(recommendation_id, request)
        await db.commit()
        await db.refresh(rec)
        return RecommendationSchema(
            id=rec.id,
            user_id=rec.user_id,
            actions=[ActionSchema.model_validate(a) for a in rec.actions],
            rule_id=rec.rule_id,
            rationale_en=rec.rationale_en,
            rationale_ar=rec.rationale_ar,
            user_decision=rec.user_decision,
            selected_action_id=rec.selected_action_id,
            modification_notes=rec.modification_notes,
            created_at=rec.created_at.isoformat(),
        )
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
