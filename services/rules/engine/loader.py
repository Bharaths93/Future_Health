"""YAML rule loader and validator."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Optional
import yaml

try:
    from engine.models import RuleDefinition
except ImportError:
    from services.rules.engine.models import RuleDefinition


def _find_rules_directory() -> Path:
    """Locate rules directory across development and production layouts."""
    current = Path(__file__).resolve().parent
    for _ in range(5):
        candidate = current / "rules"
        if candidate.is_dir() and any(candidate.glob("*.yaml")):
            return candidate
        candidate2 = current / "services" / "rules" / "rules"
        if candidate2.is_dir():
            return candidate2
        current = current.parent
    return Path.cwd() / "rules"


class RuleLoader:
    """Loads and caches YAML rule definitions."""

    def __init__(self, rules_dir: Optional[Path] = None):
        self.rules_dir = rules_dir or _find_rules_directory()
        self._rules: Dict[str, RuleDefinition] = {}
        self.reload()

    def reload(self) -> None:
        """Scan directory and parse all YAML rule files."""
        self._rules.clear()
        if not self.rules_dir.exists():
            return

        for filepath in self.rules_dir.glob("*.yaml"):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = yaml.safe_load(f)
                    if isinstance(content, dict) and "id" in content:
                        rule = RuleDefinition.model_validate(content)
                        self._rules[rule.id] = rule
            except Exception:
                pass

    def get_all_rules(self) -> List[RuleDefinition]:
        """Return all rules ordered by descending priority."""
        return sorted(self._rules.values(), key=lambda r: r.priority, reverse=True)

    def get_rule(self, rule_id: str) -> Optional[RuleDefinition]:
        """Fetch a specific rule by ID."""
        return self._rules.get(rule_id)
