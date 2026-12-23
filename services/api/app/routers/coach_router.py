"""AI Coach interactive chat and SSE streaming routes."""

from __future__ import annotations

import json
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.ai.orchestrator.coach import CoachOrchestrator
from services.api.app.db.session import get_db
from services.api.app.models.coach import CoachMessage
from services.api.app.schemas.coach import (
    CoachMessageMetadata,
    CoachMessageRequest,
    CoachMessageSchema,
)
from services.api.app.schemas.common import BehaviorState
from services.api.app.services.action_service import ActionService
from services.api.app.services.event_service import EventService
from services.api.app.services.state_service import StateService
from services.api.app.services.user_service import UserService

router = APIRouter(prefix="/coach", tags=["AI Coach Orchestrator"])
orchestrator = CoachOrchestrator()


@router.post("/{user_id}/chat", response_model=CoachMessageSchema)
async def chat_with_coach(
    user_id: str,
    request: CoachMessageRequest,
    step_number: Optional[int] = Query(None, description="Optional step number for Aisha demo arc"),
    db: AsyncSession = Depends(get_db),
):
    """Interact with conversational coach with guardrails, fallback, and red-flag escalation."""
    user_service = UserService(db)
    state_service = StateService(db)
    action_service = ActionService(db)
    event_service = EventService(db)

    # Context gathering
    user = await user_service.get_user(user_id)
    profile = await user_service.get_or_create_profile(user_id)
    current_state = await state_service.get_current_state(user_id)
    recent_events = await event_service.get_events(user_id, limit=5)
    candidates = action_service.find_candidate_actions(
        behavior=profile.primary_behavior,
        size=profile.action_size,
        barriers=profile.barriers,
        constraints=profile.constraints,
        limit=3,
    )

    # Save user message
    user_msg = CoachMessage(
        user_id=user_id,
        role="user",
        content=request.content,
        language=request.language.value,
        metadata_json={},
    )
    db.add(user_msg)

    # Generate coach response
    response = await orchestrator.generate_response(
        message=request.content,
        current_state=current_state,
        user_profile={
            "primary_behavior": profile.primary_behavior,
            "action_size": profile.action_size,
            "context_fields": profile.context_fields,
            "barriers": profile.barriers,
        },
        recent_events=[{"event_type": e.event_type, "payload": e.payload} for e in recent_events],
        action_candidates=candidates,
        language=request.language.value,
        step_number=step_number,
    )

    # Immediate escalation transition if red-flag detected
    if response.get("is_escalation"):
        await state_service.transition_state(
            user_id=user_id,
            to_state=BehaviorState.CLINICAL_ESCALATION.value,
            trigger="red_flag_symptom_detected",
            rule_id="clinical_escalation",
            rationale_en=f"Immediate clinical safety escalation triggered by keyword: '{response.get('flagged_keyword')}'",
            rationale_ar=f"تم تفعيل بروتوكول التصعيد الطبي الفوري بناءً على الكلمة المفتاحية: '{response.get('flagged_keyword')}'",
            inputs={"flagged_keyword": response.get("flagged_keyword"), "category": response.get("flagged_category")},
        )

    # Save coach assistant message
    coach_msg = CoachMessage(
        user_id=user_id,
        role="assistant",
        content=response["content"],
        language=response["language"],
        metadata_json={
            "model_version": response.get("model_version"),
            "is_fallback": response.get("is_fallback"),
            "is_escalation": response.get("is_escalation"),
            "guardrails_active": response.get("guardrails_active"),
            "action_candidates": response.get("action_candidates", []),
        },
    )
    db.add(coach_msg)
    await db.commit()
    await db.refresh(coach_msg)

    return CoachMessageSchema(
        id=coach_msg.id,
        user_id=coach_msg.user_id,
        role=coach_msg.role,
        content=coach_msg.content,
        language=coach_msg.language,
        metadata=CoachMessageMetadata(
            model_version=response.get("model_version"),
            is_fallback=response.get("is_fallback"),
            is_escalation=response.get("is_escalation"),
            guardrails_active=response.get("guardrails_active"),
        ),
        created_at=coach_msg.created_at.isoformat(),
    )


@router.get("/{user_id}/stream")
async def stream_coach_chat(
    user_id: str,
    message: str = Query(...),
    language: str = Query("ar"),
    step_number: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Server-Sent Events (SSE) streaming endpoint for real-time coach replies."""
    user_service = UserService(db)
    state_service = StateService(db)
    action_service = ActionService(db)
    event_service = EventService(db)

    profile = await user_service.get_or_create_profile(user_id)
    current_state = await state_service.get_current_state(user_id)
    recent_events = await event_service.get_events(user_id, limit=5)
    candidates = action_service.find_candidate_actions(
        behavior=profile.primary_behavior,
        size=profile.action_size,
        barriers=profile.barriers,
        constraints=profile.constraints,
        limit=3,
    )

    async def event_generator():
        generator = orchestrator.stream_response(
            message=message,
            current_state=current_state,
            user_profile={"primary_behavior": profile.primary_behavior, "barriers": profile.barriers},
            recent_events=[{"event_type": e.event_type, "payload": e.payload} for e in recent_events],
            action_candidates=candidates,
            language=language,
            step_number=step_number,
        )
        async for chunk in generator:
            payload = json.dumps({"token": chunk}, ensure_ascii=False)
            yield f"data: {payload}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/{user_id}/messages", response_model=List[CoachMessageSchema])
async def get_messages(
    user_id: str,
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve chat conversation history for a user."""
    query = (
        select(CoachMessage)
        .where(CoachMessage.user_id == user_id)
        .order_by(CoachMessage.created_at.asc())
        .limit(limit)
    )
    result = await db.execute(query)
    messages = list(result.scalars().all())
    return [
        CoachMessageSchema(
            id=m.id,
            user_id=m.user_id,
            role=m.role,
            content=m.content,
            language=m.language,
            metadata=CoachMessageMetadata(**(m.metadata_json or {})),
            created_at=m.created_at.isoformat(),
        )
        for m in messages
    ]
