"""Audit service for compliance and consent tracking."""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.analytics import AuditLogEntry
from services.api.app.models.base import utc_now


class AuditService:
    """Manages immutable audit logging for consent checks, data access, and clinical events."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def log(
        self,
        actor: str,
        action: str,
        resource: str,
        user_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> AuditLogEntry:
        """Create and commit an audit log entry."""
        entry = AuditLogEntry(
            user_id=user_id,
            actor=actor,
            action=action,
            resource=resource,
            details=details or {},
            created_at=utc_now(),
        )
        self.db.add(entry)
        await self.db.flush()
        return entry

    async def get_logs_for_user(
        self,
        user_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> List[AuditLogEntry]:
        """Fetch audit history for a specific user ordered by latest first."""
        query = (
            select(AuditLogEntry)
            .where(AuditLogEntry.user_id == user_id)
            .order_by(AuditLogEntry.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())
