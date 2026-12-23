"""
FHIR R4 Mock Adapter — Nawayah Clinical Integration Module

LABEL: FHIR-READY (MOCK) — No live Malaffi, Sahatna, IFHAS, or Health Age integration.

This module provides:
1. FHIR R4 Observation mapping for wearable/vitals/smoking data
2. FHIR Questionnaire / QuestionnaireResponse mapping for check-ins
3. Clear extension points for future DOH/Malaffi production integration

PRODUCTION NOTE:
  Integration with Malaffi or Sahatna requires:
  - DOH/Malaffi data-sharing agreement
  - Consent enforcement per ADHICS v2 / DOH Data Protection Policy
  - Patient identity linking via UAE national ID or Emirates Health ID
  - Security audit and clinical safety review
  - This module is intentionally a stub. No PHI is transmitted.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


# ─────────────────────── FHIR R4 Resource Types ──────────────────────────────

class FHIRObservation:
    """
    FHIR R4 Observation resource stub.
    Maps Nawayah wearable and self-reported vitals to FHIR format.

    Extension point: replace `_mock_send` with live Malaffi FHIR API call.
    """

    LOINC_CODES = {
        "steps":           {"code": "55423-8",  "display": "Number of steps in unspecified time Pedometer"},
        "active_minutes":  {"code": "55411-3",  "display": "Exercise duration"},
        "sleep_hours":     {"code": "93832-4",  "display": "Sleep duration"},
        "sleep_regularity":{"code": "93831-6",  "display": "Sleep schedule regularity"},
        "smoke_free":      {"code": "72166-2",  "display": "Tobacco smoking status"},
        "heart_rate":      {"code": "8867-4",   "display": "Heart rate"},
    }

    @classmethod
    def from_behavior_event(
        cls,
        user_pseudonym_id: str,
        event_type: str,
        value: Any,
        unit: str,
        effective_date: datetime,
    ) -> Dict[str, Any]:
        """
        Map a Nawayah BehaviorEvent to a FHIR R4 Observation dict.

        NOTE: Uses pseudonym_id — never real patient identifiers.
        """
        loinc = cls.LOINC_CODES.get(event_type, {
            "code": "unknown",
            "display": event_type
        })

        return {
            "resourceType": "Observation",
            "status": "final",
            "category": [{
                "coding": [{
                    "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                    "code": "activity",
                    "display": "Activity"
                }]
            }],
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": loinc["code"],
                    "display": loinc["display"],
                }]
            },
            "subject": {
                # MOCK: pseudonym only — no real FHIR Patient reference in MVP
                "identifier": {
                    "system": "urn:nawayah:pseudonym",
                    "value": user_pseudonym_id,
                }
            },
            "effectiveDateTime": effective_date.isoformat(),
            "valueQuantity": {
                "value": value,
                "unit": unit,
                "system": "http://unitsofmeasure.org",
            },
            # Nawayah extension: consent version
            "extension": [{
                "url": "urn:nawayah:consent-version",
                "valueString": "1.0.0",
            }],
            # MOCK flag
            "_nawayah_mock": True,
        }

    @classmethod
    def from_smoking_status(
        cls,
        user_pseudonym_id: str,
        smoke_free_days: int,
        date: datetime,
    ) -> Dict[str, Any]:
        """Map smoking cessation status to FHIR Observation."""
        return {
            "resourceType": "Observation",
            "status": "final",
            "code": {
                "coding": [{
                    "system": "http://loinc.org",
                    "code": "72166-2",
                    "display": "Tobacco smoking status",
                }]
            },
            "subject": {
                "identifier": {
                    "system": "urn:nawayah:pseudonym",
                    "value": user_pseudonym_id,
                }
            },
            "effectiveDateTime": date.isoformat(),
            "valueInteger": smoke_free_days,
            "_nawayah_mock": True,
        }


class FHIRQuestionnaire:
    """
    FHIR R4 Questionnaire stub for Nawayah check-ins and barrier reports.

    Maps:
    - Recovery check-in (barrier reason) → FHIR QuestionnaireResponse
    - Self-report check-in → FHIR QuestionnaireResponse

    Extension point: submit to Malaffi FHIR server when approved.
    """

    BARRIER_QUESTIONNAIRE_ID = "nawayah-barrier-checkin-v1"
    SELF_REPORT_QUESTIONNAIRE_ID = "nawayah-selfcheck-v1"

    @classmethod
    def barrier_questionnaire(cls) -> Dict[str, Any]:
        """Return the FHIR Questionnaire definition for barrier check-ins."""
        return {
            "resourceType": "Questionnaire",
            "id": cls.BARRIER_QUESTIONNAIRE_ID,
            "status": "draft",
            "title": "Nawayah Barrier Check-in",
            "description": "Compassionate check-in after a behavior lapse to identify barriers.",
            "item": [
                {
                    "linkId": "barrier_reason",
                    "text": "What was the main reason for the pause?",
                    "type": "choice",
                    "answerValueSet": "#barrier-reasons",
                },
                {
                    "linkId": "barrier_reason_ar",
                    "text": "ما السبب الرئيسي للتوقف؟",
                    "type": "choice",
                    "answerValueSet": "#barrier-reasons",
                },
            ],
            "_nawayah_mock": True,
        }

    @classmethod
    def barrier_response(
        cls,
        user_pseudonym_id: str,
        reason: str,
        response_date: datetime,
    ) -> Dict[str, Any]:
        """Map a Nawayah barrier report to a FHIR QuestionnaireResponse."""
        return {
            "resourceType": "QuestionnaireResponse",
            "questionnaire": cls.BARRIER_QUESTIONNAIRE_ID,
            "status": "completed",
            "subject": {
                "identifier": {
                    "system": "urn:nawayah:pseudonym",
                    "value": user_pseudonym_id,
                }
            },
            "authored": response_date.isoformat(),
            "item": [
                {
                    "linkId": "barrier_reason",
                    "answer": [{"valueString": reason}],
                }
            ],
            "_nawayah_mock": True,
        }


class FHIRAdapter:
    """
    Mock FHIR adapter with extension points for future Malaffi integration.

    MOCK: All methods log and return the FHIR resource dict.
    In production: replace `_mock_send` with authenticated FHIR REST calls.

    Required for production:
    - DOH/Malaffi data-sharing agreement
    - ADHICS v2 security controls
    - Patient identity linking (Emirates Health ID)
    - TLS mutual auth + OAuth2 token to Malaffi FHIR server
    """

    def __init__(self, fhir_base_url: Optional[str] = None):
        # MOCK: no real endpoint
        self.fhir_base_url = fhir_base_url or "MOCK://fhir.malaffi.ae/r4"
        self._is_mock = fhir_base_url is None

    async def send_observation(self, observation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a FHIR Observation to the FHIR server.
        MOCK: Returns the resource as-is with a mock transaction ID.
        """
        if self._is_mock:
            return {
                "status": "mock_accepted",
                "resource": observation,
                "transaction_id": "MOCK-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S"),
                "_nawayah_mock": True,
            }
        # TODO (production): POST to self.fhir_base_url/Observation
        raise NotImplementedError("Live FHIR integration requires Malaffi approval.")

    async def send_questionnaire_response(
        self, response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send a FHIR QuestionnaireResponse.
        MOCK: Returns the resource as-is.
        """
        if self._is_mock:
            return {
                "status": "mock_accepted",
                "resource": response,
                "_nawayah_mock": True,
            }
        raise NotImplementedError("Live FHIR integration requires Malaffi approval.")

    def get_integration_status(self) -> Dict[str, str]:
        """Return integration status for transparency in API responses."""
        return {
            "status": "mock",
            "fhir_version": "R4",
            "endpoint": self.fhir_base_url,
            "note": (
                "FHIR-Ready (Mock). Production integration with Malaffi/Sahatna "
                "requires DOH approval, ADHICS controls, and patient consent enforcement."
            ),
        }


# Singleton mock adapter instance
mock_fhir_adapter = FHIRAdapter()

