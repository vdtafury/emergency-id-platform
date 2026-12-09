from typing import Literal
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel

router = APIRouter()

# Starter in-memory stub for Phase 0 contract verification (replaced by PostgreSQL + Redis in Phase 1)
_DEMO_TOKENS = {
    "demo-token-001": {
        "citizen_ref": "cit-opaque-001",
        "first_name": "Ahmed",
        "emergency_contact": "+201000000001",
        "blood_type": "O+",
        "allergies": [{"allergen": "Penicillin", "severity": "HIGH"}],
        "chronic_conditions": ["Type 1 Diabetes"],
        "current_medications": ["Insulin Glargine"],
    }
}


class BreakGlassRequest(BaseModel):
    reason: str
    responder_id: str
    institution_id: str


@router.get("/e/{token}")
def scan_emergency_card(
    token: str,
    x_responder_role: Literal["public", "paramedic", "doctor"] = Header(default="public"),
) -> dict:
    """
    NFC Emergency Scan Endpoint (SRS/SAD Section 11.2 & 14.1).
    Returns uniform 404 for unknown/revoked tokens to prevent card enumeration.
    """
    record = _DEMO_TOKENS.get(token)
    if not record:
        raise HTTPException(status_code=404, detail="Card unavailable")

    if x_responder_role == "public":
        return {
            "access_level": 0,
            "first_name": record["first_name"],
            "emergency_contact": record["emergency_contact"],
            "freshness": {"status": "CACHED", "warning": None},
        }

    return {
        "access_level": 1,
        "citizen_ref": record["citizen_ref"],
        "blood_type": record["blood_type"],
        "allergies": record["allergies"],
        "chronic_conditions": record["chronic_conditions"],
        "current_medications": record["current_medications"],
        "freshness": {
            "status": "PARTIAL_VERIFIED",
            "sources": {
                "hospital": "FRESH",
                "pharmacy": "STALE_WARNING",
            },
        },
    }


@router.post("/e/{token}/break-glass")
def break_glass_access(token: str, req: BreakGlassRequest) -> dict:
    if token not in _DEMO_TOKENS:
        raise HTTPException(status_code=404, detail="Card unavailable")
    return {
        "access_level": 2,
        "status": "GRANTED_TIMEBOXED",
        "ttl_seconds": 900,
        "audit_logged": True,
        "citizen_notified": True,
        "reason_recorded": req.reason,
    }
