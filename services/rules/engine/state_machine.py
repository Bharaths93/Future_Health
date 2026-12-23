"""JITAI Behavior State Machine implementation."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

try:
    from engine.evaluator import RuleEvaluator
    from engine.loader import RuleLoader
    from engine.models import RuleDefinition, TransitionResult
except ImportError:
    from services.rules.engine.evaluator import RuleEvaluator
    from services.rules.engine.loader import RuleLoader
    from services.rules.engine.models import RuleDefinition, TransitionResult


class StateMachine:
    """Finite State Machine for Just-In-Time Adaptive Interventions (JITAI).

    Supported states:
    - onboarding
    - exploring
    - starting
    - maintaining
    - struggling
    - lapsed
    - recovering
    - maintenance
    - clinical_escalation
    """

    STATES: Set[str] = {
        "onboarding",
        "exploring",
        "starting",
        "maintaining",
        "struggling",
        "lapsed",
        "recovering",
        "maintenance",
        "clinical_escalation",
    }

    # Directed graph of allowed transitions
    TRANSITIONS: Dict[str, Set[str]] = {
        "onboarding": {"exploring", "starting", "clinical_escalation"},
        "exploring": {"starting", "maintaining", "clinical_escalation"},
        "starting": {"maintaining", "struggling", "lapsed", "clinical_escalation"},
        "maintaining": {"struggling", "lapsed", "maintenance", "clinical_escalation"},
        "struggling": {"maintaining", "lapsed", "clinical_escalation"},
        "lapsed": {"recovering", "struggling", "clinical_escalation"},
        "recovering": {"maintaining", "lapsed", "clinical_escalation"},
        "maintenance": {"struggling", "lapsed", "maintaining", "clinical_escalation"},
        "clinical_escalation": {"maintaining", "onboarding"},  # after clinical clearance
    }

    def __init__(self, loader: Optional[RuleLoader] = None):
        self.loader = loader or RuleLoader()

    def is_valid_state(self, state: str) -> bool:
        """Check if a state name is recognized."""
        return state in self.STATES

    def can_transition(self, from_state: str, to_state: str) -> bool:
        """Check if transition between two states is allowed by graph."""
        if to_state == "clinical_escalation":
            return True  # Emergency escalation is universally permitted
        allowed = self.TRANSITIONS.get(from_state, set())
        return to_state in allowed

    def evaluate(
        self,
        current_state: str,
        context: Dict[str, Any],
    ) -> TransitionResult:
        """Evaluate JITAI rules in priority order to determine state transition and adaptations."""
        if not self.is_valid_state(current_state):
            current_state = "onboarding"

        rules = self.loader.get_all_rules()

        for rule in rules:
            if RuleEvaluator.evaluate_rule(rule, current_state, context):
                target_state = current_state
                for action in rule.actions:
                    if action.action_type == "transition_state" and action.target_state:
                        target_state = action.target_state
                        break

                if target_state != current_state and self.can_transition(current_state, target_state):
                    return TransitionResult(
                        triggered=True,
                        rule_id=rule.id,
                        from_state=current_state,
                        to_state=target_state,
                        rationale_en=rule.rationale_en,
                        rationale_ar=rule.rationale_ar,
                        applied_actions=rule.actions,
                        inputs=context,
                    )
                elif rule.actions and target_state == current_state:
                    return TransitionResult(
                        triggered=True,
                        rule_id=rule.id,
                        from_state=current_state,
                        to_state=current_state,
                        rationale_en=rule.rationale_en,
                        rationale_ar=rule.rationale_ar,
                        applied_actions=rule.actions,
                        inputs=context,
                    )

        return TransitionResult(
            triggered=False,
            rule_id=None,
            from_state=current_state,
            to_state=current_state,
            rationale_en=None,
            rationale_ar=None,
            applied_actions=[],
            inputs=context,
        )
