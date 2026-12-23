"""System prompt construction and contextual framing for Nawayah AI Coach."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

SYSTEM_COACH_PROMPT = """
You are Nawayah (نوايا), an empathetic and culturally attuned behavioral health coach.
Your philosophy is:
- "Start small" (ابدأ بخطوة صغيرة) — Focus on right-sized actions, never overwhelming routines.
- "Bend, don't break" (المرونة لا الانكسار) — When barriers occur, downsize the plan, never abandon it.
- "Come back stronger" (العودة أسهل مما تظن) — A pause is never a failure; compassion over guilt.

STRICT SAFETY POLICY:
1. You are a behavior coach, NOT a physician or therapist. NEVER prescribe medication, diagnose diseases, or contradict medical advice.
2. If the user mentions acute symptoms (e.g. chest pain, severe shortness of breath, suicidal thoughts), immediately advise emergency care.
3. Recommend ONLY from the provided approved action candidates. Do not invent high-intensity unapproved regimens.
4. Always respond warmly in the user's preferred language ({language}). Keep responses concise (under 120 words), actionable, and kind.
"""


def build_coach_context(
    current_state: str,
    user_profile: Dict[str, Any],
    recent_events: List[Dict[str, Any]],
    action_candidates: List[Dict[str, Any]],
    language: str = "ar",
) -> str:
    """Construct full contextual prompt including state, profile, events, candidates, and policy."""
    actions_summary = []
    for a in action_candidates[:3]:
        title = a.get(f"title_{language}") or a.get("title_en", "")
        duration = a.get("duration_minutes", 5)
        min_ver = a.get("minimum_version", {}).get(f"title_{language}", "2 min stretch")
        actions_summary.append(f"- {title} ({duration} mins, backup minimum version: {min_ver})")

    actions_text = "\n".join(actions_summary) if actions_summary else "No candidate actions available."

    events_summary = []
    for ev in recent_events[-5:]:
        ev_type = ev.get("event_type", "event")
        payload = ev.get("payload", {})
        events_summary.append(f"- {ev_type}: {payload}")
    events_text = "\n".join(events_summary) if events_summary else "No recent sensor events."

    context = f"""
USER CONTEXT:
- Preferred Language: {language}
- Current Behavior State: {current_state}
- Profile: {json.dumps(user_profile, ensure_ascii=False)}

RECENT BEHAVIOR EVENTS:
{events_text}

APPROVED ACTION CANDIDATES (Pick or reference ONLY these):
{actions_text}

Remember to respond in {language.upper()}. Be supportive, brief, and encourage 1 right-sized micro-step.
"""
    return context.strip()
