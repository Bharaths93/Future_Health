"""Clinical integration package — FHIR-Ready (Mock)."""
from services.api.clinical_integration.fhir_adapter import (
    FHIRAdapter,
    FHIRObservation,
    FHIRQuestionnaire,
    mock_fhir_adapter,
)

__all__ = [
    "FHIRAdapter",
    "FHIRObservation",
    "FHIRQuestionnaire",
    "mock_fhir_adapter",
]

