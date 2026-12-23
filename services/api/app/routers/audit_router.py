"""Audit log routes."""

from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.audit import AuditLogEntrySchema
from services.api.app.services.audit_service import AuditService

router = APIRouter(prefix="/audit", tags=["Privacy & Audit Trail"])


@router.get("/{user_id}", response_model=List[AuditLogEntrySchema])
async def get_audit_trail(
    user_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """View transparent consent and data access audit history."""
    service = AuditService(db)
    logs = await service.get_logs_for_user(user_id, limit=limit, offset=offset)
    return [
        AuditLogEntrySchema(
            id=entry.id,
            user_id=entry.user_id,
            actor=entry.actor,
            action=entry.action,
            resource=entry.resource,
            details=entry.details or {},
            created_at=entry.created_at.isoformat(),
        )
        for entry in logs
    ]
