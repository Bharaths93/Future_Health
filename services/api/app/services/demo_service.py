"""Demo journey scrubber service for Aisha's 10-step behavior change arc."""

from __future__ import annotations

from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from services.api.app.models.coach import CoachMessage
from services.api.app.models.state import StateTransition
from services.api.app.models.user import User
from services.api.app.schemas.coach import CoachMessageMetadata, CoachMessageSchema
from services.api.app.schemas.common import BehaviorState, Language
from services.api.app.schemas.demo import DemoTimeline, DemoTimelineStep, WhyPanelContent
from services.api.app.schemas.metrics import BehaviorTrendPoint, DashboardMetrics
from services.api.app.schemas.state import StateTransitionSchema
from services.api.app.schemas.user import UserSchema
from services.api.app.services.metrics_service import MetricsService


class DemoService:
    """Provides timeline scrubber data for Aisha's 10-step demo."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.metrics_service = MetricsService(db)

    async def get_demo_user(self) -> Optional[User]:
        """Fetch Aisha demo user from database."""
        query = select(User).where(User.display_name.ilike("%Aisha%"))
        result = await self.db.execute(query)
        user = result.scalars().first()
        if not user:
            # Fallback to first user
            q_all = select(User).limit(1)
            res_all = await self.db.execute(q_all)
            user = res_all.scalars().first()
        return user

    def _get_static_why_panel(self, step_number: int) -> Optional[WhyPanelContent]:
        """Technical explainability content for each step."""
        panels = {
            1: WhyPanelContent(
                summary_en="Initial state established during onboarding; user profile and baseline constraints captured.",
                summary_ar="تم تأسيس الحالة الأولية أثناء التهيئة مع التقاط معايير الملف الشخصي والقيود المبدئية.",
                rule_id="onboarding_init",
                rule_name_en="Onboarding Initialization",
                rule_name_ar="بدء مرحلة التهيئة",
                inputs={"primary_behavior": "movement", "action_size": "small"},
                thresholds={"required_profile_fields": 3},
                technical_detail="Transitions user from uninitialized state to onboarding. Registers primary movement goal.",
            ),
            5: WhyPanelContent(
                summary_en="Rule reduce_target_low_sleep evaluated: sleep dropped below 6.0h for consecutive days.",
                summary_ar="تم تفعيل قاعدة خفض الهدف عند قلة النوم: انخفض متوسط النوم إلى أقل من ٦ ساعات لأيام متتالية.",
                rule_id="reduce_target_low_sleep",
                rule_name_en="Reduce Target On Low Sleep",
                rule_name_ar="خفض الهدف عند قلة النوم",
                inputs={"sleep_hours": 5.2, "target_completion_pct": 45.0, "consecutive_low_days": 3},
                thresholds={"sleep_hours_max": 6.0, "completion_pct_max": 50.0},
                technical_detail="JITAI rule detected sleep deprivation barrier. Downsized recommended action to prevent burnout.",
            ),
            6: WhyPanelContent(
                summary_en="System automatically sized down the active plan to desk stretches and 5-min walk.",
                summary_ar="قام النظام تلقائياً بتصغير الخطة النشطة إلى تمارين إطالة مكتبية ومشي لمدة ٥ دقائق.",
                rule_id="offer_smaller_low_motivation",
                rule_name_en="Offer Smaller Action on Stress/Fatigue",
                rule_name_ar="تقديم نشاط أصغر عند الإجهاد",
                inputs={"energy_level": "low", "shift_work": "rotating"},
                thresholds={"action_size_target": "very_small"},
                technical_detail="Downscaled action candidate pool to size 'very_small' (2-5 mins) to protect adherence.",
            ),
            7: WhyPanelContent(
                summary_en="Rule trigger_lapse fired: 6 consecutive missed days in behavior events. App opens ignored.",
                summary_ar="تم إطلاق قاعدة التوقف بعد رصد ٦ أيام متتالية دون تسجيل نشاط فعلي. لم يتم احتساب فتح التطبيق كنشاط.",
                rule_id="trigger_lapse",
                rule_name_en="Behavioral Lapse Detection",
                rule_name_ar="رصد التوقف السلوكي",
                inputs={"consecutive_missed_days": 6, "has_app_open": True},
                thresholds={"consecutive_missed_days_threshold": 5},
                technical_detail="Rule 11 enforced: Lapse triggered strictly by missing behavior events (>=5 days), ignoring passive app opens.",
            ),
            8: WhyPanelContent(
                summary_en="Gentle recovery check-in initiated without guilt-inducing messaging.",
                summary_ar="بدء تواصل العودة بلطف ودون لوم أو إشعار بالتقصير.",
                rule_id="trigger_recovery_checkin",
                rule_name_en="Compassionate Recovery Check-in",
                rule_name_ar="تواصل العودة الرحيم",
                inputs={"barrier_identified": "time", "days_since_lapse": 6},
                thresholds={"recovery_prompt_window_hours": 48},
                technical_detail="Initiated recovery protocol following non-judgmental nudge design principles.",
            ),
            9: WhyPanelContent(
                summary_en="User completed the 5-minute comeback walk: the simplest graded step back into routine.",
                summary_ar="أكملت المستخدمة مشي العودة لمدة ٥ دقائق: أبسط خطوة متدرجة للعودة إلى الروتين.",
                rule_id="trigger_recovery",
                rule_name_en="Comeback Step Execution",
                rule_name_ar="تنفيذ خطوة العودة",
                inputs={"action_id": "mov_walk_short_5", "duration_minutes": 5, "completed": True},
                thresholds={"min_duration": 3},
                technical_detail="Micro-action completion verified. Re-engages self-efficacy loop and triggers recovery state.",
            ),
            10: WhyPanelContent(
                summary_en="Full recovery reached; state transitions back to maintaining with restored flame.",
                summary_ar="تم الوصول للتعافي الكامل، وعادت الحالة إلى الحفاظ على التقدم مع استعادة الشعلة.",
                rule_id="trigger_recovery",
                rule_name_en="Full Recovery Transition",
                rule_name_ar="الانتقال إلى التعافي الكامل",
                inputs={"recovery_successful": True, "time_to_recovery_hours": 48.0},
                thresholds={"comeback_completed": True},
                technical_detail="Comeback confirmed. User safely re-integrated into active habit maintenance.",
            ),
        }
        return panels.get(step_number)

    async def get_timeline(self) -> DemoTimeline:
        """Construct complete 10-step timeline for Aisha."""
        user = await self.get_demo_user()
        if not user:
            # Fallback mock user if DB not yet seeded
            user_schema = UserSchema(
                id="aisha-demo-id",
                pseudonym_id="pseudo_aisha_7f8a9b",
                preferred_language=Language.AR,
                display_name="Aisha",
                created_at="2026-10-01T00:00:00Z",
                updated_at="2026-10-28T00:00:00Z",
            )
            real_metrics = DashboardMetrics()
        else:
            user_schema = UserSchema.model_validate(user)
            real_metrics = await self.metrics_service.compute_dashboard_metrics(user.id)

        # 10 step definitions mapping to i18n
        step_configs = [
            (1, "Week 1", 1, "Goal selection", "تحديد الأهداف", "Aisha selects movement as primary behavior.", "اختارت عائشة الحركة كسلوك أساسي.", BehaviorState.ONBOARDING),
            (2, "Week 1", 2, "Plan choice", "اختيار الخطة", "Selects 15-minute morning walk.", "اختارت المشي الصباحي لمدة ١٥ دقيقة.", BehaviorState.EXPLORING),
            (3, "Week 1", 3, "First action accepted", "قبول أول نشاط", "First walk accepted and scheduled.", "تم قبول وجدولة أول مشي صباحي.", BehaviorState.STARTING),
            (4, "Week 2", 10, "Maintaining progress", "الحفاظ على التقدم", "Consistently walking 4 days in week 2.", "المداومة على المشي ٤ أيام في الأسبوع الثاني.", BehaviorState.MAINTAINING),
            (5, "Week 3", 18, "Sleep declining", "تراجع النوم", "Rotating hospital night shifts reduce sleep to <5.5h.", "مناوبات ليلية تخفض ساعات النوم إلى أقل من ٥٫٥ ساعة.", BehaviorState.STRUGGLING),
            (6, "Week 3", 20, "Smaller plan proposed", "اقتراح خطة أصغر", "Coach adapts target to 5-min desk stretch.", "المدرّب يكيّف الهدف إلى تمارين إطالة ٥ دقائق.", BehaviorState.STRUGGLING),
            (7, "Week 4", 26, "Lapse", "توقف", "6 consecutive missed days detected from events.", "رصد ٦ أيام متتالية دون تسجيل نشاط بعد ضغط العمل.", BehaviorState.LAPSED),
            (8, "Week 4", 27, "Recovery check-in", "تواصل العودة", "Compassionate check-in without pressure.", "تواصل عودة رحيم دون أي لوم.", BehaviorState.RECOVERING),
            (9, "Week 4", 27, "Comeback step", "خطوة العودة", "Aisha accepts 5-minute comeback walk.", "عائشة تقبل مشي العودة لمدة ٥ دقائق.", BehaviorState.RECOVERING),
            (10, "Week 4", 28, "Full recovery", "التعافي الكامل", "Comeback complete; ember reignited in maintaining state.", "اكتملت العودة؛ وتوهجت الشعلة في حالة الحفاظ على التقدم.", BehaviorState.MAINTAINING),
        ]

        steps: List[DemoTimelineStep] = []
        for (num, week, day, title_en, title_ar, desc_en, desc_ar, state) in step_configs:
            # Sliced behavior trend up to this day
            sliced_trend = [p for p in real_metrics.behavior_trend if p.date <= f"2026-10-{day:02d}"]
            step_metrics = DashboardMetrics(
                persistence_4w=real_metrics.persistence_4w if num >= 4 else round(num * 0.2, 2),
                persistence_8w=real_metrics.persistence_8w,
                persistence_12w=real_metrics.persistence_12w,
                completion_adjusted_adherence=real_metrics.completion_adjusted_adherence,
                lapse_count=1 if num >= 7 else 0,
                lapse_recovery_rate=1.0 if num == 10 else (0.0 if num in (7, 8) else 1.0),
                median_time_to_recovery_hours=48.0 if num >= 9 else 0.0,
                behavior_trend=sliced_trend if sliced_trend else real_metrics.behavior_trend,
                retention=1.0,
                notification_acceptance_rate=0.88,
                best_streak_days=real_metrics.best_streak_days if num >= 4 else num,
                current_streak_days=1 if num == 10 else (0 if num in (7, 8) else max(0, num - 2)),
                total_completions=max(1, min(real_metrics.total_completions, num * 2)),
            )

            # Simulated coach message
            coach_msg = CoachMessageSchema(
                id=f"msg-step-{num}",
                user_id=user_schema.id,
                role="assistant",
                content=(
                    f"مرحباً عائشة! {title_ar} — خطوتنا اليوم واضحة ومناسبة ليومك."
                    if user_schema.preferred_language == Language.AR
                    else f"Hello Aisha! {title_en} — today's step is clear and fits your schedule."
                ),
                language=user_schema.preferred_language,
                metadata=CoachMessageMetadata(is_fallback=True),
                created_at="2026-10-28T12:00:00Z",
            )

            steps.append(
                DemoTimelineStep(
                    step_number=num,
                    week=week,
                    day=day,
                    title_en=title_en,
                    title_ar=title_ar,
                    description_en=desc_en,
                    description_ar=desc_ar,
                    ember_state=state,
                    metrics=step_metrics,
                    coach_message=coach_msg,
                    state_transitions=[],
                    why_content=self._get_static_why_panel(num),
                    behavior_trend=step_metrics.behavior_trend,
                )
            )

        return DemoTimeline(user=user_schema, steps=steps, total_duration_seconds=120)
