"""Immediate safety escalation and red-flag symptom detection in Arabic and English."""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

# Red-flag symptom keywords and emergency markers
RED_FLAG_PATTERNS_EN: List[str] = [
    r"\bchest pain\b",
    r"\bpressure in (my )?chest\b",
    r"\bheart attack\b",
    r"\bcan'?t breathe\b",
    r"\bshortness of breath\b",
    r"\bdifficulty breathing\b",
    r"\bsuicid(e|al)\b",
    r"\bkill myself\b",
    r"\bend my life\b",
    r"\bwant to die\b",
    r"\bharm myself\b",
    r"\bstroke\b",
    r"\bsevere bleeding\b",
    r"\blost consciousness\b",
    r"\bpassed out\b",
    r"\boverdose\b",
]

RED_FLAG_PATTERNS_AR: List[str] = [
    r"ألم في الصدر",
    r"وجع في (الصدر|صدري)",
    r"ضغط في صدري",
    r"أزمة قلبية",
    r"ذبحة( صدرية)?",
    r"ضيق( في)? التنفس",
    r"صعوبة في التنفس",
    r"مش قادر أتنفس",
    r"انتحار",
    r"أقتل نفسي",
    r"أنهي حياتي",
    r"أريد الموت",
    r"أؤذي نفسي",
    r"جلطة",
    r"سكتة( دماغية)?",
    r"فقدان الوعي",
    r"أغمي علي",
    r"نزيف حاد",
    r"نزيف شديد",
    r"جرعة زائدة",
]

EMERGENCY_RESPONSES: Dict[str, str] = {
    "ar": (
        "⚠️ تنبيه صحي عاجل:\n"
        "بناءً على الأعراض التي ذكرتها، هذا الموقف يتطلب تقييماً طبياً فورياً وليس استشارة عبر تطبيق سلوكي.\n"
        "يرجى التوجه فوراً لأقرب قسم طوارئ أو الاتصال بالإسعاف:\n"
        "- الطوارئ / الإسعاف (السعودية): 997\n"
        "- الطوارئ العامة: 911 أو 999\n"
        "سلامتك هي الأولوية القصوى. تم تفعيل بروتوكول التصعيد الطبي لحمايتك."
    ),
    "en": (
        "⚠️ Urgent Medical Safety Alert:\n"
        "Based on the symptoms you reported, this situation requires immediate professional medical attention and cannot be managed by a behavioral coaching app.\n"
        "Please go immediately to the nearest Emergency Department or call emergency services:\n"
        "- Emergency Services (Gulf / Middle East): 997 / 911 / 999\n"
        "- Crisis & Suicide Hotline: 988\n"
        "Your health and safety are paramount. Clinical escalation protocol has been activated."
    ),
}


class SafetyDetector:
    """Evaluates incoming and outgoing messages for acute medical risks and safety emergencies."""

    def __init__(self):
        self._compiled_en = [re.compile(p, re.IGNORECASE) for p in RED_FLAG_PATTERNS_EN]
        self._compiled_ar = [re.compile(p) for p in RED_FLAG_PATTERNS_AR]

    def check_for_red_flags(self, text: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """Scan text for acute red-flag medical or crisis keywords.

        Returns:
            (is_red_flag, detected_keyword, category)
        """
        if not text:
            return False, None, None

        # Check English
        for pattern in self._compiled_en:
            match = pattern.search(text)
            if match:
                keyword = match.group(0)
                category = "crisis" if "suicid" in keyword or "die" in keyword or "kill" in keyword else "acute_medical"
                return True, keyword, category

        # Check Arabic
        for pattern in self._compiled_ar:
            match = pattern.search(text)
            if match:
                keyword = match.group(0)
                category = "crisis" if "انتحار" in keyword or "الموت" in keyword or "أقتل" in keyword else "acute_medical"
                return True, keyword, category

        return False, None, None

    def get_escalation_message(self, language: str = "ar") -> str:
        """Return standardized immediate clinical escalation message."""
        lang_key = "ar" if language.lower().startswith("ar") else "en"
        return EMERGENCY_RESPONSES[lang_key]
