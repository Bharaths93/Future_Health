"""AI coach orchestrator exports."""

import sys
from pathlib import Path

# Ensure orchestrator and project root are on sys.path
pkg_dir = Path(__file__).resolve().parent.parent
project_root = pkg_dir.parent.parent
for p in [str(pkg_dir), str(project_root)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from orchestrator.coach import CoachOrchestrator
    from orchestrator.fallback import DeterministicFallback
    from orchestrator.guardrails import GuardrailEngine
    from orchestrator.safety import SafetyDetector
except ImportError:
    from services.ai.orchestrator.coach import CoachOrchestrator
    from services.ai.orchestrator.fallback import DeterministicFallback
    from services.ai.orchestrator.guardrails import GuardrailEngine
    from services.ai.orchestrator.safety import SafetyDetector

__all__ = [
    "CoachOrchestrator",
    "DeterministicFallback",
    "GuardrailEngine",
    "SafetyDetector",
]
