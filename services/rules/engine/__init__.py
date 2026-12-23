"""JITAI rules engine package."""

import sys
from pathlib import Path

# Support both direct engine import and package import
pkg_dir = Path(__file__).resolve().parent.parent
project_root = pkg_dir.parent.parent
for p in [str(pkg_dir), str(project_root)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from engine.state_machine import StateMachine
    from engine.loader import RuleLoader
    from engine.evaluator import RuleEvaluator
    from engine.models import RuleDefinition, TransitionResult
except ImportError:
    from services.rules.engine.state_machine import StateMachine
    from services.rules.engine.loader import RuleLoader
    from services.rules.engine.evaluator import RuleEvaluator
    from services.rules.engine.models import RuleDefinition, TransitionResult

__all__ = ["StateMachine", "RuleLoader", "RuleEvaluator", "RuleDefinition", "TransitionResult"]
