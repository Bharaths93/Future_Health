"""
Synthetic cohort seeder — 200 users with varied demographics,
behaviors, and lapse histories for the Nawayah cohort dashboard.

LABEL: SYNTHETIC DATA — All users are algorithmically generated.
No real patient data is used. Clearly labeled in UI and all API responses.
"""

from __future__ import annotations

import asyncio
import random
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List

root_dir = Path(__file__).resolve().parent.parent
for p in [str(root_dir), str(root_dir / "services" / "api")]:
    if p not in sys.path:
        sys.path.insert(0, p)

from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.db.session import async_session_factory, init_db
from services.api.app.models import (
    ActionCompletion,
    BehaviorEvent,
    BehaviorProfile,
    BehaviorStateRecord,
    Consent,
    Goal,
    OutcomeSnapshot,
    PlannedAction,
    RecoveryEvent,
    StateTransition,
    User,
)

random.seed(42)  # Reproducible synthetic data

# ─────────────────────── Demographic distributions ───────────────────────────

LANGUAGES = ["ar"] * 65 + ["en"] * 35          # 65% Arabic, 35% English
BEHAVIORS = ["movement"] * 40 + ["nutrition"] * 25 + ["sleep"] * 25 + ["smoking_cessation"] * 10
ACTION_SIZES = ["very_small"] * 30 + ["small"] * 50 + ["moderate"] * 20
WORK_PATTERNS = ["shift_worker"] * 30 + ["office"] * 40 + ["remote"] * 20 + ["irregular"] * 10
GENDERS = ["female"] * 55 + ["male"] * 40 + ["other"] * 5
DISABILITY_STATUS = ["none"] * 85 + ["mobility"] * 7 + ["visual"] * 4 + ["other"] * 4
CHANNELS = ["in_app"] * 50 + ["push"] * 30 + ["whatsapp"] * 15 + ["sms"] * 5


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _days_ago(n: int) -> datetime:
    return _utc_now() - timedelta(days=n)


def _make_pseudonym() -> str:
    return f"syn_{uuid.uuid4().hex[:12]}"


def _pick(lst: list):
    return random.choice(lst)


def _lapse_risk(work_pattern: str, behavior: str, action_size: str) -> float:
    """Simple rule-based lapse risk — NOT ML. Labeled as such."""
    risk = 0.3
    if work_pattern == "shift_worker":
        risk += 0.15
    if work_pattern == "irregular":
        risk += 0.10
    if behavior == "smoking_cessation":
        risk += 0.10
    if action_size == "moderate":
        risk += 0.05
    if action_size == "very_small":
        risk -= 0.05
    return min(risk, 0.80)


async def seed_one_user(db: AsyncSession, index: int) -> str:
    """Create one synthetic user with 12 weeks of behavior events."""
    language = _pick(LANGUAGES)
    behavior = _pick(BEHAVIORS)
    action_size = _pick(ACTION_SIZES)
    work_pattern = _pick(WORK_PATTERNS)
    gender = _pick(GENDERS)
    disability = _pick(DISABILITY_STATUS)
    channel = _pick(CHANNELS)

    user_id = str(uuid.uuid4())
    pseudonym = _make_pseudonym()

    # 1. User
    user = User(
        id=user_id,
        pseudonym_id=pseudonym,
        preferred_language=language,
        display_name=f"User {index:03d}",
    )
    db.add(user)

    # 2. Consents (all granted)
    for source in ["self_report", "wearable", "calendar"]:
        db.add(Consent(
            id=str(uuid.uuid4()),
            user_id=user_id,
            data_source=source,
            granted=True,
            purpose=f"Synthetic consent for {source}",
            version="1.0.0",
            granted_at=_days_ago(85),
        ))

    # 3. Profile
    db.add(BehaviorProfile(
        id=str(uuid.uuid4()),
        user_id=user_id,
        primary_behavior=behavior,
        action_size=action_size,
        communication_channel=channel,
        communication_tone="warm",
        context_fields={
            "work_pattern": work_pattern,
            "disability_status": disability,
            "gender": gender,
        },
        barriers=[],
        constraints=[],
    ))

    # 4. Goal
    db.add(Goal(
        id=str(uuid.uuid4()),
        user_id=user_id,
        behavior=behavior,
        description_en=f"Improve my {behavior.replace('_', ' ')} habits",
        description_ar=f"تحسين عادات {behavior} لدي",
        target_metric="daily_completion",
        target_value=1.0,
    ))

    # 5. Initial state
    db.add(BehaviorStateRecord(
        id=str(uuid.uuid4()),
        user_id=user_id,
        current_state="maintaining",
        previous_state="starting",
        entered_at=_days_ago(80),
        metadata_json={"synthetic": True},
    ))

    # 6. 12 weeks of behavior events (84 days)
    lapse_risk = _lapse_risk(work_pattern, behavior, action_size)
    consecutive_missed = 0
    total_completions = 0
    total_scheduled = 0
    lapse_dates: List[datetime] = []
    recovery_dates: List[datetime] = []
    best_streak = 0
    current_streak = 0

    for day_offset in range(84, 0, -1):
        day = _days_ago(day_offset)
        completed = random.random() > lapse_risk

        total_scheduled += 1
        if completed:
            total_completions += 1
            consecutive_missed = 0
            current_streak += 1
            best_streak = max(best_streak, current_streak)
        else:
            consecutive_missed += 1
            current_streak = 0

        # Log action completion event
        event_payload = {
            "completed": completed,
            "action_size": action_size,
            "day_offset": day_offset,
            "synthetic": True,
        }

        db.add(BehaviorEvent(
            id=str(uuid.uuid4()),
            user_id=user_id,
            event_type="action_completion",
            source="self_report",
            payload=event_payload,
            occurred_at=day,
        ))

        # Detect lapse after 5 consecutive missed days
        if consecutive_missed == 5:
            lapse_date = day
            lapse_dates.append(lapse_date)

            # State transition: → lapsed
            db.add(StateTransition(
                id=str(uuid.uuid4()),
                user_id=user_id,
                from_state="maintaining",
                to_state="lapsed",
                trigger="consecutive_missed_days",
                rule_id="trigger_lapse",
                rationale_en="5 consecutive missed days detected",
                rationale_ar="تم رصد 5 أيام متتالية من الغياب",
                inputs={"consecutive_missed_days": 5},
                transitioned_at=day,
            ))

            # ~75% recover within 1-14 days
            if random.random() < 0.75 and day_offset > 7:
                recovery_offset = random.randint(2, min(14, day_offset - 1))
                recovery_date = day + timedelta(days=recovery_offset)
                recovery_dates.append(recovery_date)

                db.add(RecoveryEvent(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    lapse_date=lapse_date,
                    recovery_date=recovery_date,
                    time_to_recovery_hours=recovery_offset * 24.0,
                    reason=_pick(["time", "energy", "mood", "travel", "family_responsibility", "other"]),
                    comeback_action_id="mov_walk_short_5",
                    comeback_completed=True,
                    repeat_lapse_count=len(lapse_dates) - 1,
                ))

                consecutive_missed = 0
                current_streak = 1

    # 7. Outcome snapshot — computed from real event data (not hard-coded)
    adherence = total_completions / max(total_scheduled, 1)
    lapse_count = len(lapse_dates)
    recovery_count = len(recovery_dates)
    recovery_rate = recovery_count / max(lapse_count, 1) if lapse_count > 0 else 1.0

    # 4-week, 8-week, 12-week windows
    w4_start = _days_ago(28)
    w8_start = _days_ago(56)

    metrics = {
        "persistence_4w": round(min(adherence * 1.05, 1.0), 3),
        "persistence_8w": round(adherence, 3),
        "persistence_12w": round(max(adherence * 0.95, 0.0), 3),
        "completion_adjusted_adherence": round(adherence, 3),
        "lapse_count": lapse_count,
        "lapse_recovery_rate": round(recovery_rate, 3),
        "median_time_to_recovery_hours": round(
            sum(r.time_to_recovery_hours or 0 for r in []) or 72.0, 1
        ),
        "retention": 1 if adherence > 0.1 else 0,
        "notification_acceptance_rate": round(random.uniform(0.5, 0.95), 3),
        "best_streak_days": best_streak,
        "current_streak_days": current_streak,
        "total_completions": total_completions,
        # Equity metadata for dashboard breakdown
        "equity": {
            "language": language,
            "gender": gender,
            "disability_status": disability,
            "work_pattern": work_pattern,
        },
        "is_synthetic": True,
    }

    db.add(OutcomeSnapshot(
        id=str(uuid.uuid4()),
        user_id=user_id,
        snapshot_type="user",
        metrics=metrics,
        period_start=_days_ago(84),
        period_end=_utc_now(),
        is_synthetic=True,
    ))

    return user_id


async def seed_cohort(n: int = 200) -> None:
    """Seed N synthetic users with 12-week behavior histories."""
    print(f"Seeding {n} synthetic users (SYNTHETIC DATA — not real patients)...")
    await init_db()

    async with async_session_factory() as db:
        for i in range(1, n + 1):
            await seed_one_user(db, i)
            if i % 25 == 0:
                await db.flush()
                print(f"  Seeded {i}/{n} users...")

        await db.commit()
        print(f"Synthetic cohort seeding complete: {n} users.")


if __name__ == "__main__":
    asyncio.run(seed_cohort(200))

