"""User, Profile, Consent, and Goal routes."""

from __future__ import annotations

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import get_db
from services.api.app.schemas.user import (
    BehaviorProfileSchema,
    ConsentSchema,
    CreateGoalRequest,
    CreateProfileRequest,
    CreateUserRequest,
    GoalSchema,
    SetConsentRequest,
    UserSchema,
)
from services.api.app.services.consent_service import ConsentService
from services.api.app.services.exceptions import EntityNotFoundError
from services.api.app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users & Onboarding"])


@router.post("", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: CreateUserRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create a new user with generated pseudonym."""
    service = UserService(db)
    user = await service.create_user(request)
    await db.commit()
    await db.refresh(user)
    return UserSchema(
        id=user.id,
        pseudonym_id=user.pseudonym_id,
        preferred_language=user.preferred_language,
        display_name=user.display_name,
        created_at=user.created_at.isoformat(),
        updated_at=user.updated_at.isoformat(),
    )


@router.get("/{user_id}", response_model=UserSchema)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get user by ID."""
    service = UserService(db)
    try:
        user = await service.get_user(user_id)
        return UserSchema(
            id=user.id,
            pseudonym_id=user.pseudonym_id,
            preferred_language=user.preferred_language,
            display_name=user.display_name,
            created_at=user.created_at.isoformat(),
            updated_at=user.updated_at.isoformat(),
        )
    except EntityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.get("/{user_id}/profile", response_model=BehaviorProfileSchema)
async def get_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get behavioral profile for user."""
    service = UserService(db)
    profile = await service.get_or_create_profile(user_id)
    return BehaviorProfileSchema(
        id=profile.id,
        user_id=profile.user_id,
        primary_behavior=profile.primary_behavior,
        action_size=profile.action_size,
        communication_channel=profile.communication_channel,
        communication_tone=profile.communication_tone,
        context_fields=profile.context_fields or {},
        barriers=profile.barriers or [],
        constraints=profile.constraints or [],
        created_at=profile.created_at.isoformat(),
        updated_at=profile.updated_at.isoformat(),
    )


@router.post("/{user_id}/profile", response_model=BehaviorProfileSchema)
async def update_profile(
    user_id: str,
    request: CreateProfileRequest,
    db: AsyncSession = Depends(get_db),
):
    """Create or update behavioral profile."""
    service = UserService(db)
    profile = await service.get_or_create_profile(user_id, request)
    await db.commit()
    await db.refresh(profile)
    return BehaviorProfileSchema(
        id=profile.id,
        user_id=profile.user_id,
        primary_behavior=profile.primary_behavior,
        action_size=profile.action_size,
        communication_channel=profile.communication_channel,
        communication_tone=profile.communication_tone,
        context_fields=profile.context_fields or {},
        barriers=profile.barriers or [],
        constraints=profile.constraints or [],
        created_at=profile.created_at.isoformat(),
        updated_at=profile.updated_at.isoformat(),
    )


@router.get("/{user_id}/consents", response_model=List[ConsentSchema])
async def get_consents(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """List all consent states for user."""
    service = ConsentService(db)
    consents = await service.get_all_consents(user_id)
    return [
        ConsentSchema(
            id=c.id,
            user_id=c.user_id,
            data_source=c.data_source,
            granted=c.granted,
            purpose=c.purpose,
            version=c.version,
            granted_at=c.granted_at.isoformat() if c.granted_at else None,
            withdrawn_at=c.withdrawn_at.isoformat() if c.withdrawn_at else None,
            withdrawal_reason=c.withdrawal_reason,
        )
        for c in consents
    ]


@router.post("/{user_id}/consents", response_model=ConsentSchema)
async def set_consent(
    user_id: str,
    request: SetConsentRequest,
    db: AsyncSession = Depends(get_db),
):
    """Set or update user consent for a specific data source."""
    service = ConsentService(db)
    consent = await service.set_consent(
        user_id=user_id,
        data_source=request.data_source.value,
        granted=request.granted,
    )
    await db.commit()
    await db.refresh(consent)
    return ConsentSchema(
        id=consent.id,
        user_id=consent.user_id,
        data_source=consent.data_source,
        granted=consent.granted,
        purpose=consent.purpose,
        version=consent.version,
        granted_at=consent.granted_at.isoformat() if consent.granted_at else None,
        withdrawn_at=consent.withdrawn_at.isoformat() if consent.withdrawn_at else None,
        withdrawal_reason=consent.withdrawal_reason,
    )


@router.get("/{user_id}/goals", response_model=List[GoalSchema])
async def get_goals(
    user_id: str,
    db: AsyncSession = Depends(get_db),
):
    """List goals for user."""
    service = UserService(db)
    goals = await service.get_goals(user_id)
    return [
        GoalSchema(
            id=g.id,
            user_id=g.user_id,
            behavior=g.behavior,
            description_en=g.description_en,
            description_ar=g.description_ar,
            target_metric=g.target_metric,
            target_value=g.target_value,
            created_at=g.created_at.isoformat(),
        )
        for g in goals
    ]


@router.post("/{user_id}/goals", response_model=GoalSchema, status_code=status.HTTP_201_CREATED)
async def add_goal(
    user_id: str,
    request: CreateGoalRequest,
    db: AsyncSession = Depends(get_db),
):
    """Add a new behavioral goal."""
    service = UserService(db)
    goal = await service.add_goal(user_id, request)
    await db.commit()
    await db.refresh(goal)
    return GoalSchema(
        id=goal.id,
        user_id=goal.user_id,
        behavior=goal.behavior,
        description_en=goal.description_en,
        description_ar=goal.description_ar,
        target_metric=goal.target_metric,
        target_value=goal.target_value,
        created_at=goal.created_at.isoformat(),
    )
