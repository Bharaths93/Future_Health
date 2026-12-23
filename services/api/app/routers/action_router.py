"""Action library API routes."""

from __future__ import annotations

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.action import ActionSchema
from services.api.app.services.action_service import ActionService

router = APIRouter(prefix="/actions", tags=["Action Library"])


@router.get("", response_model=List[ActionSchema])
async def list_actions(
    behavior: Optional[str] = Query(None, description="movement | nutrition | sleep | smoking_cessation"),
    size: Optional[str] = Query(None, description="very_small | small | moderate"),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve atomic actions from library with optional filtering."""
    service = ActionService(db)
    actions = service.get_all_cached_actions()

    filtered = []
    for a in actions:
        if behavior and a.get("behavior") != behavior:
            continue
        if size and a.get("size") != size:
            continue
        filtered.append(ActionSchema.model_validate(a))

    return filtered


@router.get("/{action_id}", response_model=ActionSchema)
async def get_action(
    action_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Fetch single action details by ID."""
    service = ActionService(db)
    cached = service.get_cached_action(action_id)
    if not cached:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Action '{action_id}' not found in library",
        )
    return ActionSchema.model_validate(cached)


@router.post("/sync", status_code=status.HTTP_200_OK)
async def sync_actions(
    db: AsyncSession = Depends(get_db),
):
    """Synchronize actions.json into database table."""
    service = ActionService(db)
    synced = await service.sync_actions_to_db()
    await db.commit()
    return {"message": f"Successfully synchronized {synced} actions into database", "synced_count": synced}
