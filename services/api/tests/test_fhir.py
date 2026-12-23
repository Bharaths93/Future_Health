"""
FHIR Adapter Unit Tests.

Verifies:
- LOINC code mappings for wearable, sleep, and smoking behaviors
- FHIR R4 Observation resource synthesis
- Pseudonym identity usage (no real PHI transmitted)
- Questionnaire and QuestionnaireResponse mapping
- Mock adapter integration status and transmission stub
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent.parent.parent
for p in [str(root_dir), str(root_dir / "services" / "api")]:
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest
from services.api.clinical_integration.fhir_adapter import FHIRObservation, FHIRQuestionnaire, FHIRAdapter


def test_fhir_observation_mapping_steps():
    obs = FHIRObservation.from_behavior_event(
        user_pseudonym_id="pseudo_auh_99",
        event_type="steps",
        value=7450,
        unit="steps",
        effective_date=datetime.now(timezone.utc),
    )
    assert obs["resourceType"] == "Observation"
    assert obs["status"] == "final"
    assert obs["code"]["coding"][0]["code"] == "55423-8"
    assert obs["subject"]["identifier"]["value"] == "pseudo_auh_99"
    assert obs["valueQuantity"]["value"] == 7450
    assert obs["_nawayah_mock"] is True


def test_fhir_observation_mapping_sleep():
    obs = FHIRObservation.from_behavior_event(
        user_pseudonym_id="pseudo_auh_99",
        event_type="sleep_hours",
        value=6.5,
        unit="hours",
        effective_date=datetime.now(timezone.utc),
    )
    assert obs["resourceType"] == "Observation"
    assert obs["code"]["coding"][0]["code"] == "93832-4"
    assert obs["valueQuantity"]["value"] == 6.5


def test_fhir_smoking_status():
    obs = FHIRObservation.from_smoking_status(
        user_pseudonym_id="pseudo_auh_99",
        smoke_free_days=14,
        date=datetime.now(timezone.utc),
    )
    assert obs["resourceType"] == "Observation"
    assert obs["code"]["coding"][0]["code"] == "72166-2"
    assert obs["valueInteger"] == 14


def test_fhir_questionnaire_definition_and_response():
    q = FHIRQuestionnaire.barrier_questionnaire()
    assert q["resourceType"] == "Questionnaire"
    assert q["id"] == "nawayah-barrier-checkin-v1"

    resp = FHIRQuestionnaire.barrier_response(
        user_pseudonym_id="pseudo_auh_99",
        reason="time_constraints",
        response_date=datetime.now(timezone.utc),
    )
    assert resp["resourceType"] == "QuestionnaireResponse"
    assert resp["status"] == "completed"
    assert resp["subject"]["identifier"]["value"] == "pseudo_auh_99"
    assert resp["item"][0]["answer"][0]["valueString"] == "time_constraints"


@pytest.mark.asyncio
async def test_fhir_adapter_mock_send_and_status():
    adapter = FHIRAdapter()
    status = adapter.get_integration_status()
    assert status["status"] == "mock"
    assert status["fhir_version"] == "R4"

    obs = FHIRObservation.from_behavior_event(
        user_pseudonym_id="pseudo_auh_99",
        event_type="steps",
        value=5000,
        unit="steps",
        effective_date=datetime.now(timezone.utc),
    )
    result = await adapter.send_observation(obs)
    assert result["status"] == "mock_accepted"
    assert result["transaction_id"].startswith("MOCK-")
    assert result["_nawayah_mock"] is True
