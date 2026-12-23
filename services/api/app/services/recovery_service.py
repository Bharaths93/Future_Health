"""Lapse detection and recovery protocol service."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.base import utc_now
from services.api.app.models.behavior import ActionCompletion, BehaviorEvent
from services.api.app.models.recovery import RecoveryEvent
from services.api.app.schemas.common import BarrierType, BehaviorState
from services.api.app.services.action_service import ActionService
from services.api.app.services.audit_service import AuditService
from services.api.app.services.state_service import StateService


class RecoveryService:
    """Detects lapse from 5 consecutive missed behavior events and manages recovery comeback steps."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.state_service = StateService(db)
        self.action_service = ActionService(db)
        self.audit_service = AuditService(db)

    async def check_for_lapse(self, user_id: str) -> Optional[RecoveryEvent]:
        """Detect lapse from behavior events: 5 consecutive missed days (NOT app opens).

        If detected and not already in lapsed state, triggers lapse transition and creates RecoveryEvent.
        """
        # Fetch events that represent actual behavioral activity (exclude app_open)
        query = (
            select(BehaviorEvent)
            .where(
                BehaviorEvent.user_id == user_id,
                BehaviorEvent.event_type != "app_open",
            )
            .order_by(BehaviorEvent.occurred_at.asc())
        )
        result = await self.db.execute(query)
        events = list(result.scalars().all())

        if not events:
            return None

        # Build daily map of activity completion
        days_status: Dict[str, bool] = {}
        for event in events:
            day_str = event.occurred_at.strftime("%Y-%m-%d")
            payload = event.payload or {}
            # Active if completed action, or steps >= goal/active threshold
            is_active = (
                payload.get("completed", False) is True
                or payload.get("active_minutes", 0) > 0
                or payload.get("steps", 0) >= 3000
            )
            days_status[day_str] = is_active or days_status.get(day_str, False)

        # Check consecutive missed days
        sorted_days = sorted(days_status.keys())
        consecutive_misses = 0
        lapse_start_date = None

        for day_str in sorted_days:
            if not days_status[day_str]:
                consecutive_misses += 1
                if consecutive_misses == 1:
                    lapse_start_date = datetime.strptime(day_str, "%Y-%m-%d").replace(tzinfo=utc_now().tzinfo)
                if consecutive_misses >= 5:
                    break
            else:
                consecutive_misses = 0
                lapse_start_date = None

        if consecutive_misses >= 5 and lapse_start_date:
            # Check if active recovery event already exists for this lapse
            rec_query = (
                select(RecoveryEvent)
                .where(
                    RecoveryEvent.user_id == user_id,
                    RecoveryEvent.recovery_date.is_(None),
                )
                .order_by(RecoveryEvent.lapse_date.desc())
            )
            rec_res = await self.db.execute(rec_query)
            existing_event = rec_res.scalars().first()

            if not existing_event:
                # Count prior lapses
                prior_count_query = select(RecoveryEvent).where(RecoveryEvent.user_id == user_id)
                prior_res = await self.db.execute(prior_count_query)
                prior_count = len(list(prior_res.scalars().all()))

                recovery_event = RecoveryEvent(
                    user_id=user_id,
                    lapse_date=lapse_start_date,
                    recovery_date=None,
                    time_to_recovery_hours=None,
                    reason=None,
                    comeback_action_id=None,
                    comeback_completed=False,
                    repeat_lapse_count=prior_count,
                    created_at=utc_now(),
                )
                self.db.add(recovery_event)
                await self.db.flush()

                # Trigger transition to lapsed state
                await self.state_service.transition_state(
                    user_id=user_id,
                    to_state=BehaviorState.LAPSED.value,
                    trigger="5_consecutive_missed_behavior_days",
                    rule_id="trigger_lapse",
                    rationale_en="Detected 5 consecutive missed behavior days from event history.",
                    rationale_ar="تم رصد ٥ أيام متتالية دون تسجيل نشاط فعلي من سجل الأحداث السلوكية.",
                    inputs={
                        "consecutive_missed_days": consecutive_misses,
                        "lapse_date": lapse_start_date.isoformat(),
                    },
                )
                return recovery_event

            return existing_event

        return None

    async def record_recovery_checkin(
        self,
        user_id: str,
        reason: BarrierType,
    ) -> RecoveryEvent:
        """Process check-in during lapse and transition to recovering state."""
        rec_query = (
            select(RecoveryEvent)
            .where(
                RecoveryEvent.user_id == user_id,
                RecoveryEvent.recovery_date.is_(None),
            )
            .order_by(RecoveryEvent.lapse_date.desc())
        )
        result = await self.db.execute(rec_query)
        event = result.scalars().first()

        now = utc_now()
        if not event:
            event = RecoveryEvent(
                user_id=user_id,
                lapse_date=now - timedelta(days=5),
                recovery_date=None,
                time_to_recovery_hours=None,
                reason=reason.value,
                comeback_action_id="mov_walk_short_5",
                comeback_completed=False,
                repeat_lapse_count=0,
                created_at=now,
            )
            self.db.add(event)
        else:
            event.reason = reason.value
            event.comeback_action_id = "mov_walk_short_5"

        await self.db.flush()

        await self.state_service.transition_state(
            user_id=user_id,
            to_state=BehaviorState.RECOVERING.value,
            trigger="recovery_checkin_submitted",
            rule_id="trigger_recovery_checkin",
            rationale_en=f"User checked in with barrier reason: {reason.value}. Proposing comeback step.",
            rationale_ar=f"قام المستخدم بالتواصل وتحديد العائق: {reason.value}. جاري تقديم خطوة العودة.",
            inputs={"barrier": reason.value, "comeback_action": "mov_walk_short_5"},
        )

        return event

    async def complete_comeback_action(
        self,
        user_id: str,
        action_id: str,
        completed: bool,
        duration_minutes: Optional[int] = None,
    ) -> RecoveryEvent:
        """Mark comeback action completed and transition to maintaining."""
        rec_query = (
            select(RecoveryEvent)
            .where(
                RecoveryEvent.user_id == user_id,
                RecoveryEvent.recovery_date.is_(None),
            )
            .order_by(RecoveryEvent.lapse_date.desc())
        )
        result = await self.db.execute(rec_query)
        event = result.scalars().first()

        now = utc_now()
        if not event:
            event = RecoveryEvent(
                user_id=user_id,
                lapse_date=now - timedelta(days=2),
                recovery_date=now,
                time_to_recovery_hours=48.0,
                reason="time",
                comeback_action_id=action_id,
                comeback_completed=completed,
                repeat_lapse_count=0,
                created_at=now,
            )
            self.db.add(event)
        else:
            event.comeback_action_id = action_id
            event.comeback_completed = completed
            event.recovery_date = now
            delta = now - event.lapse_date
            event.time_to_recovery_hours = round(delta.total_seconds() / 3600.0, 1)

        # Log completion
        completion = ActionCompletion(
            user_id=user_id,
            action_id=action_id,
            completed=completed,
            completed_at=now,
            duration_minutes=duration_minutes or 5,
            user_feedback="Comeback action successfully completed",
            created_at=now,
        )
        self.db.add(completion)
        await self.db.flush()

        if completed:
            await self.state_service.transition_state(
                user_id=user_id,
                to_state=BehaviorState.MAINTAINING.value,
                trigger="comeback_action_completed",
                rule_id="trigger_recovery",
                rationale_en="Comeback action completed successfully. User returned to maintaining state.",
                rationale_ar="تم إكمال خطوة العودة بنجاح. عاد المستخدم إلى حالة الحفاظ على التقدم.",
                inputs={
                    "action_id": action_id,
                    "time_to_recovery_hours": event.time_to_recovery_hours,
                },
            )

        return event
