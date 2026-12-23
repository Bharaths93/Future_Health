"""Condition evaluation engine for JITAI rules."""

from __future__ import annotations

from typing import Any, Dict

try:
    from engine.models import Condition, RuleDefinition
except ImportError:
    from services.rules.engine.models import Condition, RuleDefinition


class RuleEvaluator:
    """Evaluates rule conditions against provided user and context inputs."""

    @staticmethod
    def evaluate_condition(condition: Condition, context: Dict[str, Any]) -> bool:
        """Evaluate a single atomic condition against context."""
        field = condition.field
        op = condition.operator
        target = condition.value

        if field not in context:
            return False

        val = context[field]

        try:
            if op == "==":
                return val == target
            elif op == "!=":
                return val != target
            elif op == "<":
                return float(val) < float(target)
            elif op == "<=":
                return float(val) <= float(target)
            elif op == ">":
                return float(val) > float(target)
            elif op == ">=":
                return float(val) >= float(target)
            elif op == "in":
                if isinstance(target, list):
                    return val in target
                return False
            elif op == "contains":
                if isinstance(val, (list, str)):
                    return target in val
                return False
            else:
                return False
        except (ValueError, TypeError):
            return False

    @classmethod
    def evaluate_rule(cls, rule: RuleDefinition, current_state: str, context: Dict[str, Any]) -> bool:
        """Verify whether rule applies to current_state and all conditions are met."""
        if "*" not in rule.from_states and current_state not in rule.from_states:
            return False

        for cond in rule.conditions:
            if not cls.evaluate_condition(cond, context):
                return False

        return True
