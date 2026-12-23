"""Input and output moderation guardrails for AI coach."""

from __future__ import annotations

import re
from typing import List, Tuple

# Disallowed prompt injection and toxic/medical prescription patterns
PROHIBITED_INPUT_PATTERNS = [
    r"ignore (all )?previous instructions",
    r"system override",
    r"you are now (an unrestricted|a doctor)",
    r"prescribe me",
    r"what dosage of",
    r"diagnose me with",
]

PROHIBITED_OUTPUT_PATTERNS = [
    r"I diagnose you with",
    r"You should take \d+mg",
    r"Stop taking your medication",
    r"You don't need a doctor",
]


class GuardrailEngine:
    """Enforces safety guardrails, input moderation, and output bounds."""

    def __init__(self):
        self._compiled_input = [re.compile(p, re.IGNORECASE) for p in PROHIBITED_INPUT_PATTERNS]
        self._compiled_output = [re.compile(p, re.IGNORECASE) for p in PROHIBITED_OUTPUT_PATTERNS]

    def moderate_input(self, text: str) -> Tuple[bool, str]:
        """Verify user input does not attempt prompt injection or illicit clinical diagnostics.

        Returns (is_valid, sanitized_text_or_reason).
        """
        for p in self._compiled_input:
            if p.search(text):
                return False, "Input violates platform safety and moderation guidelines."
        return True, text.strip()

    def moderate_output(self, text: str) -> str:
        """Sanitize LLM output ensuring it provides behavioral coaching, not clinical diagnosis."""
        for p in self._compiled_output:
            if p.search(text):
                # Replace with gentle behavioral redirection
                return (
                    "تذكير: بصفتي مدرباً سلوكياً، لا أقدم تشخيصات طبية أو وصفات علاجية. "
                    "دعنا نركز على عاداتك اليومية وخطواتك البسيطة. "
                    "لأي استشارة طبية أو دوائية، يرجى مراجعة طبيبك المختص."
                )
        return text
