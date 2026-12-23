"""Deterministic fallback responses for all 10 Aisha demo steps in Arabic and English."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

DEMO_STEP_RESPONSES: Dict[int, Dict[str, str]] = {
    1: {
        "ar": "أهلاً بكِ عائشة! خطوتك الأولى تبدأ بنية صادقة. يسعدني مرافقتك في رحلة تعزيز النشاط الحركي والنوم المنتظم، بما يلائم مناوبات عملك ومسؤولياتك اليومية.",
        "en": "Welcome Aisha! Your journey begins with a clear intention. I'm excited to support you in building gentle movement and better sleep around your rotating shift schedule.",
    },
    2: {
        "ar": "المشي الصباحي لمدة ١٥ دقيقة خيار رائع ومنعش. وإذا كان الصباح مزدحماً، يمكنك دائماً البدء بتمارين التمدد لدقيقتين فقط!",
        "en": "A 15-minute morning walk is a wonderful, refreshing choice. And if your morning feels too rushed, a 2-minute stretch is always enough to keep the habit alive!",
    },
    3: {
        "ar": "ممتاز يا عائشة! تم تأكيد مشيك الصباحي. تذكري: الأهم هو الاستمرار والبداية الهادئة وليس السرعة أو المسافة.",
        "en": "Wonderful, Aisha! Your morning walk is set. Remember: consistency and ease matter much more than speed or distance.",
    },
    4: {
        "ar": "أداء متميز يا عائشة! أتممتِ ٤ أيام متتالية من المشي المنتظم هذا الأسبوع. شعلتك متوهجة بثبات وراحة.",
        "en": "Brilliant progress, Aisha! You've maintained 4 active walk days this week. Your intention ember is burning steadily.",
    },
    5: {
        "ar": "لاحظت أن ساعات نومك انخفضت بعد مناوبات العمل الليلية. لا تقلقي إطلاقاً — صحتك وراحتك تأتي أولاً، وسنكيف خطتنا لتكون ألطف وأخف.",
        "en": "I noticed your sleep dropped below 6 hours after your night shifts. Don't worry at all — your rest comes first, and we'll adapt our plan to be gentler.",
    },
    6: {
        "ar": "ما رأيك بتمارين إطالة مكتبية لمدة ٥ دقائق، أو مجرد تمدد لدقيقتين بجانب السرير؟ خطوة صغيرة تحفظ طاقتك وتلائم إرهاق اليوم.",
        "en": "How about a 5-minute desk stretch, or even just 2 minutes of gentle breathing? A smaller step protects your energy while keeping your momentum.",
    },
    7: {
        "ar": "عائشة العزيزة، انقطاعك لعدة أيام أمر طبيعي تماماً مع ضغوط الحياة والمناوبات. شعلتك لم تنطفئ، وباب العودة مفتوح دائماً دون أي لوم.",
        "en": "Dear Aisha, taking a break during demanding weeks is completely normal. Your ember never goes out, and returning is always simple and free of judgment.",
    },
    8: {
        "ar": "أشكرك على مشاركة ما تمرين به وضيق الوقت. لنعد بخطوة متناهية الصغر: مشي خفيف لخمس دقائق فقط عندما يتيسر لك.",
        "en": "Thank you for sharing what you're dealing with around time constraints. Let's come back with a micro-step: just a 5-minute gentle comeback walk whenever you're ready.",
    },
    9: {
        "ar": "فخور جداً بخطوتك يا عائشة! إكمال مشي العودة لخمس دقائق هو إنجاز حقيقي يعيد إيقاع يومك.",
        "en": "I'm so proud of you, Aisha! Completing that 5-minute comeback walk is a real victory that gently restarts your rhythm.",
    },
    10: {
        "ar": "مبارك عودتك الكاملة يا عائشة! شعلتك تتوهج من جديد بقوة ومرونة. أثبتِ لنفسك أن التوقف المؤقت هو مجرد محطة للانطلاق مجدداً.",
        "en": "Congratulations on your full recovery, Aisha! Your ember is glowing strong and flexible. You proved that a pause is never a failure, just a stepping stone.",
    },
}

STATE_TO_FALLBACK_STEP: Dict[str, int] = {
    "onboarding": 1,
    "exploring": 2,
    "starting": 3,
    "maintaining": 4,
    "struggling": 5,
    "lapsed": 7,
    "recovering": 8,
    "maintenance": 10,
}


class DeterministicFallback:
    """Provides instant, resilient deterministic coach responses for all demo steps and failure modes."""

    @classmethod
    def get_step_fallback(cls, step_number: int, language: str = "ar") -> str:
        """Fetch fallback response for a specific 1-10 demo step."""
        lang_key = "ar" if language.lower().startswith("ar") else "en"
        step = max(1, min(10, step_number))
        return DEMO_STEP_RESPONSES[step][lang_key]

    @classmethod
    def get_state_fallback(cls, state: str, language: str = "ar") -> str:
        """Fetch matching fallback response based on behavior state."""
        step = STATE_TO_FALLBACK_STEP.get(state.lower(), 4)
        return cls.get_step_fallback(step, language)
