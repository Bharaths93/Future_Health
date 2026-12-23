"""Aisha Demo Data Seeder.

Seeds Aisha's complete 4-week behavior arc:
- 34yo female, Arabic & English, movement + sleep focus
- Rotating hospital shifts, family caregiving responsibilities
- Week 1: Onboarding & baseline habit formation (15-min walk, ~6,500 steps, ~7.2h sleep)
- Week 2: Consistent maintenance (4 active days, ~7,000 steps, ~6.8h sleep)
- Week 3: Shift disruption & declining sleep (sleep < 5.5h, completion < 50%, target resized)
- Week 4: Lapse (6 consecutive missed days), followed by compassionate check-in and 5-minute comeback walk recovery
- Pre-computed dashboard metrics derived from real events
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
import sys
from pathlib import Path

# Ensure root and packages are on sys.path
root_dir = Path(__file__).resolve().parent.parent
api_dir = root_dir / "services" / "api"
for p in [str(root_dir), str(api_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.config import settings
from services.api.app.db.session import async_session_factory, init_db
from services.api.app.models import (
    ActionCompletion,
    ActionModel,
    AuditLogEntry,
    BarrierReport,
    BehaviorEvent,
    BehaviorProfile,
    BehaviorStateRecord,
    CoachMessage,
    Consent,
    Goal,
    OutcomeSnapshot,
    PlannedAction,
    Recommendation,
    RecoveryEvent,
    StateTransition,
    User,
)
from services.api.app.schemas.common import ActionSize, BarrierType, Behavior, BehaviorState, CommunicationChannel, DataSource, Language
from services.api.app.services.action_service import ActionService
from services.api.app.services.metrics_service import MetricsService


async def seed_aisha() -> str:
    """Execute complete Aisha demo scenario seeding."""
    print("Initializing database tables...")
    await init_db()

    async with async_session_factory() as db:
        print("Syncing action library...")
        action_service = ActionService(db)
        await action_service.sync_actions_to_db()

        # Check if Aisha already exists; if so, clear previous seed
        query = select(User).where(User.display_name == "عائشة (Aisha)")
        res = await db.execute(query)
        existing_user = res.scalars().first()
        if existing_user:
            print(f"Cleaning up previous seed for user {existing_user.id}...")
            await db.delete(existing_user)
            await db.commit()

        # Anchor base date: exactly 4 weeks (28 days) ending today
        base_now = datetime.now(timezone.utc)
        start_date = base_now - timedelta(days=28)

        # 1. User
        aisha = User(
            pseudonym_id="pseudo_aisha_riyadh_7f8a9b",
            preferred_language="ar",
            display_name="عائشة (Aisha)",
            created_at=start_date,
            updated_at=base_now,
        )
        db.add(aisha)
        await db.flush()
        user_id = aisha.id
        print(f"Created user Aisha: {user_id}")

        # 2. Consents
        consents = [
            Consent(
                user_id=user_id,
                data_source=DataSource.SELF_REPORT.value,
                granted=True,
                purpose="Behavior adaptation and daily reflection",
                granted_at=start_date,
            ),
            Consent(
                user_id=user_id,
                data_source=DataSource.WEARABLE.value,
                granted=True,
                purpose="Step counts and sleep pattern tracking",
                granted_at=start_date,
            ),
            Consent(
                user_id=user_id,
                data_source=DataSource.CALENDAR.value,
                granted=True,
                purpose="Rotating shift conflict detection",
                granted_at=start_date,
            ),
            Consent(
                user_id=user_id,
                data_source=DataSource.HEALTH_AGE.value,
                granted=False,  # Selective privacy demonstration
                purpose="Cardiometabolic age calculation",
                granted_at=None,
            ),
        ]
        db.add_all(consents)

        # 3. BehaviorProfile
        profile = BehaviorProfile(
            user_id=user_id,
            primary_behavior=Behavior.MOVEMENT.value,
            action_size=ActionSize.SMALL.value,
            communication_channel=CommunicationChannel.IN_APP.value,
            communication_tone="empathetic",
            context_fields={
                "age": 34,
                "occupation": "Pediatric Nurse",
                "work_shifts": "rotating_12h_shifts",
                "caregiving": True,
                "caregiving_detail": "Mother of two + elderly parent support",
                "mobility_needs": "none",
                "weather_sensitivity": True,
            },
            barriers=["time", "energy", "family_responsibility"],
            constraints=["irregular_schedule"],
            created_at=start_date,
            updated_at=base_now,
        )
        db.add(profile)

        # 4. Goals
        goals = [
            Goal(
                user_id=user_id,
                behavior=Behavior.MOVEMENT.value,
                description_en="Walk at least 15 minutes 4 days a week",
                description_ar="المشي لمدة ١٥ دقيقة على الأقل ٤ أيام أسبوعياً",
                target_metric="active_minutes",
                target_value=15.0,
                created_at=start_date,
            ),
            Goal(
                user_id=user_id,
                behavior=Behavior.SLEEP.value,
                description_en="Maintain 7 hours of restorative sleep",
                description_ar="الحفاظ على ٧ ساعات من النوم الصحي المنتظم",
                target_metric="sleep_hours",
                target_value=7.0,
                created_at=start_date,
            ),
        ]
        db.add_all(goals)

        # 5. Behavior Events over 4 Weeks (28 days)
        # Week 1: Days 1-7 (Good habit formation)
        # Week 2: Days 8-14 (Maintaining)
        # Week 3: Days 15-21 (Sleep decline < 5.5h, low activity)
        # Week 4: Days 22-27 (6 missed days - LAPSE), Day 27 (Recovery checkin & Comeback), Day 28 (Full recovery)
        events = []
        completions = []

        for day in range(1, 29):
            day_time = start_date + timedelta(days=day)

            if day <= 7:
                # Week 1: Consistent
                steps = 6200 + (day * 150)
                active_min = 15
                sleep = 7.2
                completed = True
            elif day <= 14:
                # Week 2: Strong maintenance
                steps = 6800 + ((day % 3) * 200)
                active_min = 15
                sleep = 6.8
                completed = (day % 7) not in (2, 5)  # 5 days active
            elif day <= 21:
                # Week 3: Rotating night shifts, declining sleep & activity
                steps = 3800 - ((day - 14) * 200)
                active_min = 5 if day in (15, 17) else 0
                sleep = 5.1 if day >= 17 else 5.8
                completed = day in (15, 17)
            elif day <= 26:
                # Week 4: Days 22-26 (5 missed days -> triggers lapse)
                steps = 1800
                active_min = 0
                sleep = 4.9
                completed = False
            elif day == 27:
                # Day 27: 6th missed morning, evening recovery check-in + comeback walk
                steps = 3400
                active_min = 5
                sleep = 6.5
                completed = True
            else:
                # Day 28: Recovered, steady morning walk
                steps = 5500
                active_min = 15
                sleep = 7.0
                completed = True

            # Wearable sensor event
            events.append(
                BehaviorEvent(
                    user_id=user_id,
                    event_type="daily_metric",
                    source=DataSource.WEARABLE.value,
                    payload={
                        "steps": steps,
                        "active_minutes": active_min,
                        "sleep_hours": sleep,
                        "sleep_regularity": 0.85 if sleep >= 6.5 else 0.45,
                        "completed": completed,
                    },
                    occurred_at=day_time,
                    created_at=day_time,
                )
            )

            # Planned action completion
            if completed:
                action_id = "mov_walk_morning_15" if day < 20 else ("mov_walk_short_5" if day >= 27 else "mov_desk_stretch_5")
                completions.append(
                    ActionCompletion(
                        user_id=user_id,
                        action_id=action_id,
                        completed=True,
                        completed_at=day_time,
                        duration_minutes=active_min,
                        user_feedback="Felt good and energized" if day < 15 else "Adapted to shift schedule",
                        created_at=day_time,
                    )
                )

        db.add_all(events)
        db.add_all(completions)

        # 6. Barrier Report on Day 20 and Day 27
        barrier_day_20 = start_date + timedelta(days=20)
        db.add(
            BarrierReport(
                user_id=user_id,
                barrier_type=BarrierType.ENERGY.value,
                description="Double shift at pediatric ward; exhausted",
                reported_at=barrier_day_20,
            )
        )
        barrier_day_27 = start_date + timedelta(days=27, hours=10)
        db.add(
            BarrierReport(
                user_id=user_id,
                barrier_type=BarrierType.TIME.value,
                description="Overwhelmed by hospital shift and eldercare duties",
                reported_at=barrier_day_27,
            )
        )

        # 7. Recommendations
        recom_day_3 = start_date + timedelta(days=3)
        recom_day_20 = start_date + timedelta(days=20)
        recom_day_27 = start_date + timedelta(days=27, hours=14)

        db.add(
            Recommendation(
                user_id=user_id,
                actions=[action_service.get_cached_action("mov_walk_morning_15")],
                rule_id="initial_habit_start",
                rationale_en="Initial morning walk chosen during onboarding.",
                rationale_ar="تم اختيار المشي الصباحي المبدئي أثناء التهيئة.",
                user_decision="accept",
                selected_action_id="mov_walk_morning_15",
                created_at=recom_day_3,
            )
        )
        db.add(
            Recommendation(
                user_id=user_id,
                actions=[
                    action_service.get_cached_action("mov_desk_stretch_5"),
                    action_service.get_cached_action("mov_walk_short_5"),
                ],
                rule_id="reduce_target_low_sleep",
                rationale_en="Sleep dropped below 6.0h. Proposing micro 5-min actions.",
                rationale_ar="انخفض النوم عن ٦ ساعات. تم اقتراح أنشطة مصغرة ٥ دقائق.",
                user_decision="accept",
                selected_action_id="mov_desk_stretch_5",
                created_at=recom_day_20,
            )
        )
        db.add(
            Recommendation(
                user_id=user_id,
                actions=[action_service.get_cached_action("mov_walk_short_5")],
                rule_id="trigger_recovery_checkin",
                rationale_en="5-minute comeback walk: the gentlest on-ramp after a pause.",
                rationale_ar="مشي العودة لخمس دقائق: الخطوة الألطف لاستئناف نشاطك.",
                user_decision="accept",
                selected_action_id="mov_walk_short_5",
                created_at=recom_day_27,
            )
        )

        # 8. State Transitions
        t1 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.ONBOARDING.value,
            to_state=BehaviorState.STARTING.value,
            trigger="onboarding_completed",
            rule_id="onboarding_init",
            rationale_en="User completed onboarding and accepted initial action.",
            rationale_ar="أكملت المستخدمة التهيئة وقبلت النشاط الأولي.",
            inputs={"primary_behavior": "movement"},
            transitioned_at=start_date + timedelta(days=3),
        )
        t2 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.STARTING.value,
            to_state=BehaviorState.MAINTAINING.value,
            trigger="streak_achieved",
            rule_id="habit_formation",
            rationale_en="Completed consecutive actions in week 1.",
            rationale_ar="أتمت أنشطة متتالية بنجاح في الأسبوع الأول.",
            inputs={"completed_days": 5},
            transitioned_at=start_date + timedelta(days=7),
        )
        t3 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.MAINTAINING.value,
            to_state=BehaviorState.STRUGGLING.value,
            trigger="low_sleep_deprivation",
            rule_id="reduce_target_low_sleep",
            rationale_en="Sleep below 6h and completion below 50% during hospital night shifts.",
            rationale_ar="تراجع النوم عن ٦ ساعات ونسبة الإنجاز عن ٥٠٪ أثناء المناوبات الليلية.",
            inputs={"sleep_hours": 5.1, "completion_pct": 30.0},
            transitioned_at=start_date + timedelta(days=19),
        )
        t4 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.STRUGGLING.value,
            to_state=BehaviorState.LAPSED.value,
            trigger="5_consecutive_missed_behavior_days",
            rule_id="trigger_lapse",
            rationale_en="Detected 5 consecutive missed days in behavior events.",
            rationale_ar="رصد ٥ أيام متتالية دون تسجيل نشاط فعلي.",
            inputs={"consecutive_missed_days": 5},
            transitioned_at=start_date + timedelta(days=26),
        )
        t5 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.LAPSED.value,
            to_state=BehaviorState.RECOVERING.value,
            trigger="recovery_checkin_submitted",
            rule_id="trigger_recovery_checkin",
            rationale_en="User completed check-in, identifying time barrier.",
            rationale_ar="تواصلت المستخدمة وحددت عائق ضيق الوقت.",
            inputs={"barrier": "time"},
            transitioned_at=start_date + timedelta(days=27, hours=12),
        )
        t6 = StateTransition(
            user_id=user_id,
            from_state=BehaviorState.RECOVERING.value,
            to_state=BehaviorState.MAINTAINING.value,
            trigger="comeback_action_completed",
            rule_id="trigger_recovery",
            rationale_en="5-minute comeback walk completed. Returned to maintaining.",
            rationale_ar="أكملت مشي العودة لخمس دقائق، وعادت لحالة الحفاظ على التقدم.",
            inputs={"action_id": "mov_walk_short_5", "duration_minutes": 5},
            transitioned_at=start_date + timedelta(days=28),
        )
        db.add_all([t1, t2, t3, t4, t5, t6])

        # Active state record (Day 28: Maintaining)
        state_record = BehaviorStateRecord(
            user_id=user_id,
            current_state=BehaviorState.MAINTAINING.value,
            previous_state=BehaviorState.RECOVERING.value,
            entered_at=start_date + timedelta(days=28),
            metadata_json={"recovered": True, "comeback_action": "mov_walk_short_5"},
        )
        db.add(state_record)

        # 9. Recovery Event
        rec_event = RecoveryEvent(
            user_id=user_id,
            lapse_date=start_date + timedelta(days=22),
            recovery_date=start_date + timedelta(days=27, hours=18),
            time_to_recovery_hours=48.0,
            reason=BarrierType.TIME.value,
            comeback_action_id="mov_walk_short_5",
            comeback_completed=True,
            repeat_lapse_count=0,
            created_at=start_date + timedelta(days=26),
        )
        db.add(rec_event)

        # 10. Coach Messages
        coach_msgs = [
            CoachMessage(
                user_id=user_id,
                role="assistant",
                content="أهلاً بكِ عائشة! خطوتك الأولى تبدأ بنية صادقة. يسعدني مرافقتك في رحلة تعزيز النشاط الحركي والنوم المنتظم، بما يلائم مناوبات عملك ومسؤولياتك اليومية.",
                language="ar",
                metadata_json={"is_fallback": True, "step": 1},
                created_at=start_date + timedelta(days=1),
            ),
            CoachMessage(
                user_id=user_id,
                role="assistant",
                content="لاحظت أن ساعات نومك انخفضت بعد مناوبات العمل الليلية. لا تقلقي إطلاقاً — صحتك وراحتك تأتي أولاً، وسنكيف خطتنا لتكون ألطف وأخف.",
                language="ar",
                metadata_json={"is_fallback": True, "step": 5},
                created_at=start_date + timedelta(days=19),
            ),
            CoachMessage(
                user_id=user_id,
                role="assistant",
                content="عائشة العزيزة، انقطاعك لعدة أيام أمر طبيعي تماماً مع ضغوط الحياة والمناوبات. شعلتك لم تنطفئ، وباب العودة مفتوح دائماً دون أي لوم.",
                language="ar",
                metadata_json={"is_fallback": True, "step": 7},
                created_at=start_date + timedelta(days=26),
            ),
            CoachMessage(
                user_id=user_id,
                role="assistant",
                content="أشكرك على مشاركة ما تمرين به وضيق الوقت. لنعد بخطوة متناهية الصغر: مشي خفيف لخمس دقائق فقط عندما يتيسر لك.",
                language="ar",
                metadata_json={"is_fallback": True, "step": 8},
                created_at=start_date + timedelta(days=27, hours=12),
            ),
            CoachMessage(
                user_id=user_id,
                role="assistant",
                content="مبارك عودتك الكاملة يا عائشة! شعلتك تتوهج من جديد بقوة ومرونة. أثبتِ لنفسك أن التوقف المؤقت هو مجرد محطة للانطلاق مجدداً.",
                language="ar",
                metadata_json={"is_fallback": True, "step": 10},
                created_at=start_date + timedelta(days=28),
            ),
        ]
        db.add_all(coach_msgs)

        # 11. Audit entries
        audit_entries = [
            AuditLogEntry(
                user_id=user_id,
                actor="system",
                action="user_created",
                resource=f"user:{user_id}",
                details={"pseudonym_id": aisha.pseudonym_id},
                created_at=start_date,
            ),
            AuditLogEntry(
                user_id=user_id,
                actor="rules_engine",
                action="target_downsized",
                resource="recommendation",
                details={"rule_id": "reduce_target_low_sleep", "sleep_hours": 5.1},
                created_at=start_date + timedelta(days=19),
            ),
            AuditLogEntry(
                user_id=user_id,
                actor="rules_engine",
                action="lapse_detected",
                resource="state_transition",
                details={"consecutive_missed_days": 5},
                created_at=start_date + timedelta(days=26),
            ),
            AuditLogEntry(
                user_id=user_id,
                actor="recovery_protocol",
                action="comeback_completed",
                resource="recovery_event",
                details={"action_id": "mov_walk_short_5", "time_to_recovery_hours": 48.0},
                created_at=start_date + timedelta(days=28),
            ),
        ]
        db.add_all(audit_entries)
        await db.flush()

        # 12. Compute Real Outcome Metrics from Data (Rule 12)
        print("Computing real dashboard metrics from seeded events...")
        metrics_service = MetricsService(db)
        metrics = await metrics_service.compute_dashboard_metrics(user_id)

        snapshot = OutcomeSnapshot(
            user_id=user_id,
            snapshot_type="user",
            metrics=metrics.model_dump(),
            period_start=start_date,
            period_end=base_now,
            is_synthetic=False,
            created_at=base_now,
        )
        db.add(snapshot)

        await db.commit()
        print(f"Successfully seeded Aisha demo data! Adherence: {metrics.completion_adjusted_adherence}, Lapses: {metrics.lapse_count}, Trend points: {len(metrics.behavior_trend)}")
        return user_id


if __name__ == "__main__":
    asyncio.run(seed_aisha())
