"""Consent management and enforcement service."""

from __future__ import annotations

from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.user import Consent
from services.api.app.schemas.common import DataSource
from services.api.app.services.audit_service import AuditService
from services.api.app.services.exceptions import ConsentRequiredError


class ConsentService:
    """Enforces and manages user data access consent at the service layer."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit_service = AuditService(db)

    async def get_consent(self, user_id: str, data_source: str) -> Optional[Consent]:
        """Fetch consent record for user and data source."""
        query = select(Consent).where(
            Consent.user_id == user_id,
            Consent.data_source == data_source,
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_consents(self, user_id: str) -> List[Consent]:
        """Fetch all consent preferences for a user."""
        query = select(Consent).where(Consent.user_id == user_id)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def set_consent(
        self,
        user_id: str,
        data_source: str,
        granted: bool,
        purpose: str = "Behavior adaptation and progress tracking",
        version: str = "v1.0",
        withdrawal_reason: Optional[str] = None,
    ) -> Consent:
        """Create or update user consent record."""
        consent = await self.get_consent(user_id, data_source)
        now = utc_now()

        if consent is None:
            consent = Consent(
                user_id=user_id,
                data_source=data_source,
                granted=granted,
                purpose=purpose,
                version=version,
                granted_at=now if granted else None,
                withdrawn_at=now if not granted else None,
                withdrawal_reason=withdrawal_reason,
            )
            self.db.add(consent)
        else:
            consent.granted = granted
            consent.purpose = purpose
            consent.version = version
            if granted:
                consent.granted_at = now
                consent.withdrawn_at = None
                consent.withdrawal_reason = None
            else:
                consent.withdrawn_at = now
                consent.withdrawal_reason = withdrawal_reason

        await self.db.flush()

        await self.audit_service.log(
            actor=f"user:{user_id}",
            action="consent_updated",
            resource=f"consent:{data_source}",
            user_id=user_id,
            details={"data_source": data_source, "granted": granted, "purpose": purpose},
        )
        return consent

    async def enforce_consent(
        self,
        user_id: str,
        data_source: str,
        purpose: Optional[str] = None,
        actor: str = "system",
    ) -> bool:
        """Enforce consent check at the service layer on every data access.

        Raises ConsentRequiredError if not granted.
        Logs every consent check into the audit log.
        """
        consent = await self.get_consent(user_id, data_source)
        granted = consent.granted if consent else False

        await self.audit_service.log(
            actor=actor,
            action="consent_checked",
            resource=f"data_source:{data_source}",
            user_id=user_id,
            details={"granted": granted, "purpose": purpose},
        )

        if not granted:
            raise ConsentRequiredError(user_id=user_id, data_source=data_source, purpose=purpose)

        return True
