"""User management and profiling service."""

from __future__ import annotations

import hashlib
import uuid
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.behavior import Goal
from services.api.app.models.user import BehaviorProfile, User
from services.api.app.schemas.common import ActionSize, Behavior, CommunicationChannel, Language
from services.api.app.schemas.user import (
    ContextFields,
    CreateGoalRequest,
    CreateProfileRequest,
    CreateUserRequest,
)
from services.api.app.services.audit_service import AuditService
from services.api.app.services.consent_service import ConsentService
from services.api.app.services.exceptions import EntityNotFoundError


class UserService:
    """Manages user identity, pseudonymization, behavioral profile, and goals."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit_service = AuditService(db)
        self.consent_service = ConsentService(db)

    def _generate_pseudonym(self, display_name: str) -> str:
        """Create privacy-preserving pseudonym identifier."""
        raw = f"{display_name}_{uuid.uuid4().hex[:8]}"
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
        clean_name = "".join(c for c in display_name.lower() if c.isalnum()) or "user"
        return f"pseudo_{clean_name}_{digest}"

    async def create_user(self, request: CreateUserRequest) -> User:
        """Create a new user record with generated pseudonym."""
        pseudonym_id = self._generate_pseudonym(request.display_name)
        user = User(
            id=str(uuid.uuid4()),
            pseudonym_id=pseudonym_id,
            preferred_language=request.preferred_language.value,
            display_name=request.display_name,
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self.db.add(user)
        await self.db.flush()

        await self.audit_service.log(
            actor="system",
            action="user_created",
            resource=f"user:{user.id}",
            user_id=user.id,
            details={"pseudonym_id": pseudonym_id, "language": user.preferred_language},
        )
        return user

    async def get_user(self, user_id: str) -> User:
        """Fetch user by ID or raise EntityNotFoundError."""
        user = await self.db.get(User, user_id)
        if not user:
            raise EntityNotFoundError("User", user_id)
        return user

    async def get_or_create_profile(
        self,
        user_id: str,
        request: Optional[CreateProfileRequest] = None,
    ) -> BehaviorProfile:
        """Retrieve existing profile or initialize new behavioral profile."""
        query = select(BehaviorProfile).where(BehaviorProfile.user_id == user_id)
        result = await self.db.execute(query)
        profile = result.scalar_one_or_none()

        if profile:
            if request:
                profile.primary_behavior = request.primary_behavior.value
                profile.action_size = request.action_size.value
                profile.communication_channel = request.communication_channel.value
                if request.communication_tone:
                    profile.communication_tone = request.communication_tone
                if request.context_fields:
                    profile.context_fields = request.context_fields.model_dump(exclude_unset=True)
                if request.barriers is not None:
                    profile.barriers = request.barriers
                if request.constraints is not None:
                    profile.constraints = request.constraints
                profile.updated_at = utc_now()
                await self.db.flush()
            return profile

        # Create new
        req = request or CreateProfileRequest()
        profile = BehaviorProfile(
            user_id=user_id,
            primary_behavior=req.primary_behavior.value,
            action_size=req.action_size.value,
            communication_channel=req.communication_channel.value,
            communication_tone=req.communication_tone or "empathetic",
            context_fields=req.context_fields.model_dump(exclude_unset=True) if req.context_fields else {},
            barriers=req.barriers or [],
            constraints=req.constraints or [],
            created_at=utc_now(),
            updated_at=utc_now(),
        )
        self.db.add(profile)
        await self.db.flush()
        return profile

    async def add_goal(self, user_id: str, request: CreateGoalRequest) -> Goal:
        """Record a behavioral goal for the user."""
        goal = Goal(
            user_id=user_id,
            behavior=request.behavior.value,
            description_en=request.description_en,
            description_ar=request.description_ar,
            target_metric=request.target_metric,
            target_value=request.target_value,
            created_at=utc_now(),
        )
        self.db.add(goal)
        await self.db.flush()
        return goal

    async def get_goals(self, user_id: str) -> List[Goal]:
        """Fetch all goals for a user."""
        query = select(Goal).where(Goal.user_id == user_id).order_by(Goal.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
