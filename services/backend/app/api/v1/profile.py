from typing import Literal
from fastapi import APIRouter, Query

router = APIRouter()


@router.get("/citizens/{ref}/profile")
def get_federated_profile(
    ref: str,
    purpose: Literal[
        "emergency_care",
        "hospital_treatment",
        "pharmacy_dispense",
        "insurance_check",
        "civil_service",
    ] = Query(...),
) -> dict:
    """
    Purpose-scoped federated profile aggregation endpoint (SRS/SAD Section 9.3 & 14.1).
    Demonstrates Partial Availability contract structure.
    """
    return {
        "citizen_ref": ref,
        "purpose": purpose,
        "partial_availability": True,
        "sections": {
            "emergency_summary": {
                "status": "AVAILABLE",
                "source": "read_model",
                "verification_status": "VERIFIED",
            },
            "hospital_records": {
                "status": "UNAVAILABLE_TIMEOUT",
                "warning": "Hospital adapter unreachable; do not assume absence of recent updates.",
            },
        },
    }
