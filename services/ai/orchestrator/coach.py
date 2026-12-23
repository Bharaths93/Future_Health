"""Nawayah AI Coach Orchestrator with multi-provider, guardrails, fallback, and SSE streaming."""

from __future__ import annotations

import asyncio
from datetime import datetime
import sys
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Optional
import openai

# Ensure both orchestrator and project root are on sys.path
pkg_dir = Path(__file__).resolve().parent.parent
project_root = pkg_dir.parent.parent
for p in [str(pkg_dir), str(project_root)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from orchestrator.fallback import DeterministicFallback
    from orchestrator.guardrails import GuardrailEngine
    from orchestrator.prompts import SYSTEM_COACH_PROMPT, build_coach_context
    from orchestrator.safety import SafetyDetector
except ImportError:
    from services.ai.orchestrator.fallback import DeterministicFallback
    from services.ai.orchestrator.guardrails import GuardrailEngine
    from services.ai.orchestrator.prompts import SYSTEM_COACH_PROMPT, build_coach_context
    from services.ai.orchestrator.safety import SafetyDetector

try:
    from app.config import settings
except ImportError:
    from services.api.app.config import settings


class CoachOrchestrator:
    """Orchestrates LLM coaching interactions with strict guardrails and safety escalations."""

    def __init__(self):
        self.safety_detector = SafetyDetector()
        self.guardrail_engine = GuardrailEngine()
        self.provider = settings.LLM_PROVIDER
        self.model = settings.LLM_MODEL
        self._init_client()

    def _init_client(self) -> None:
        """Initialize provider-specific LLM client or configure mock mode."""
        self.client = None
        if self.provider == "openai" and settings.LLM_API_KEY:
            self.client = openai.AsyncOpenAI(api_key=settings.LLM_API_KEY)
        elif self.provider == "azure_openai" and settings.AZURE_OPENAI_ENDPOINT and settings.LLM_API_KEY:
            self.client = openai.AsyncAzureOpenAI(
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.LLM_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            )
        else:
            # MOCK provider fallback when keys are absent or LLM_PROVIDER=mock
            self.provider = "mock"

    async def generate_response(
        self,
        message: str,
        current_state: str = "maintaining",
        user_profile: Optional[Dict[str, Any]] = None,
        recent_events: Optional[List[Dict[str, Any]]] = None,
        action_candidates: Optional[List[Dict[str, Any]]] = None,
        language: str = "ar",
        step_number: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate response with moderation, immediate red-flag escalation, or deterministic fallback."""
        user_profile = user_profile or {}
        recent_events = recent_events or []
        action_candidates = action_candidates or []
        lang_key = "ar" if language.lower().startswith("ar") else "en"

        # 1. IMMEDIATE RED-FLAG & SAFETY CHECK (Rule 9)
        is_red_flag, keyword, category = self.safety_detector.check_for_red_flags(message)
        if is_red_flag:
            escalation_msg = self.safety_detector.get_escalation_message(lang_key)
            return {
                "content": escalation_msg,
                "role": "assistant",
                "language": lang_key,
                "is_escalation": True,
                "is_fallback": True,
                "guardrails_active": True,
                "model_version": "safety-escalation-v1",
                "action_candidates": [],
                "flagged_keyword": keyword,
                "flagged_category": category,
            }

        # 2. INPUT MODERATION
        is_safe, moderated_text = self.guardrail_engine.moderate_input(message)
        if not is_safe:
            return {
                "content": moderated_text,
                "role": "assistant",
                "language": lang_key,
                "is_escalation": False,
                "is_fallback": True,
                "guardrails_active": True,
                "model_version": "moderation-v1",
                "action_candidates": [],
            }

        # 3. IF MOCK PROVIDER OR DETERMINISTIC STEP REQUESTED
        if self.provider == "mock" or step_number is not None:
            # MOCK: Deterministic response for all demo steps
            if step_number is not None:
                reply = DeterministicFallback.get_step_fallback(step_number, lang_key)
            else:
                reply = DeterministicFallback.get_state_fallback(current_state, lang_key)

            return {
                "content": reply,
                "role": "assistant",
                "language": lang_key,
                "is_escalation": False,
                "is_fallback": True,
                "guardrails_active": True,
                "model_version": "mock-fallback-v1",  # MOCK
                "action_candidates": action_candidates[:3],
            }

        # 4. LIVE LLM CALL (OPENAI / AZURE)
        system_content = SYSTEM_COACH_PROMPT.format(language="Arabic" if lang_key == "ar" else "English")
        user_context = build_coach_context(
            current_state=current_state,
            user_profile=user_profile,
            recent_events=recent_events,
            action_candidates=action_candidates,
            language=lang_key,
        )

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "system", "content": user_context},
                    {"role": "user", "content": moderated_text},
                ],
                max_tokens=250,
                temperature=0.7,
            )
            raw_content = response.choices[0].message.content or ""
            clean_content = self.guardrail_engine.moderate_output(raw_content)

            return {
                "content": clean_content,
                "role": "assistant",
                "language": lang_key,
                "is_escalation": False,
                "is_fallback": False,
                "guardrails_active": True,
                "model_version": self.model,
                "action_candidates": action_candidates[:3],
            }
        except Exception:
            fallback_text = DeterministicFallback.get_state_fallback(current_state, lang_key)
            return {
                "content": fallback_text,
                "role": "assistant",
                "language": lang_key,
                "is_escalation": False,
                "is_fallback": True,
                "guardrails_active": True,
                "model_version": f"fallback-{self.model}",
                "action_candidates": action_candidates[:3],
            }

    async def stream_response(
        self,
        message: str,
        current_state: str = "maintaining",
        user_profile: Optional[Dict[str, Any]] = None,
        recent_events: Optional[List[Dict[str, Any]]] = None,
        action_candidates: Optional[List[Dict[str, Any]]] = None,
        language: str = "ar",
        step_number: Optional[int] = None,
    ) -> AsyncGenerator[str, None]:
        """SSE streaming generator yielding tokens or word chunks."""
        is_red_flag, _, _ = self.safety_detector.check_for_red_flags(message)
        lang_key = "ar" if language.lower().startswith("ar") else "en"

        if is_red_flag:
            escalation_msg = self.safety_detector.get_escalation_message(lang_key)
            words = escalation_msg.split(" ")
            for w in words:
                yield f"{w} "
                await asyncio.sleep(0.02)
            return

        if self.provider == "mock" or step_number is not None or not self.client:
            # MOCK stream: chunk deterministic response
            if step_number is not None:
                text = DeterministicFallback.get_step_fallback(step_number, lang_key)
            else:
                text = DeterministicFallback.get_state_fallback(current_state, lang_key)
            words = text.split(" ")
            for w in words:
                yield f"{w} "
                await asyncio.sleep(0.03)
            return

        # Live streaming from OpenAI
        system_content = SYSTEM_COACH_PROMPT.format(language="Arabic" if lang_key == "ar" else "English")
        user_context = build_coach_context(
            current_state=current_state,
            user_profile=user_profile or {},
            recent_events=recent_events or [],
            action_candidates=action_candidates or [],
            language=lang_key,
        )

        try:
            stream = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "system", "content": user_context},
                    {"role": "user", "content": message},
                ],
                max_tokens=250,
                temperature=0.7,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                if delta:
                    yield delta
        except Exception:
            fallback_text = DeterministicFallback.get_state_fallback(current_state, lang_key)
            for w in fallback_text.split(" "):
                yield f"{w} "
                await asyncio.sleep(0.02)
