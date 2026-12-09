from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Emergency Platform — AI/ML Suggestion Service",
    version="0.1.0",
    description="Track 01: Off-critical-path medication ranking & drug-allergy interaction suggestions (Human-in-the-loop).",
)


class SuggestRequest(BaseModel):
    raw_medication: str
    known_allergies: list[str] = []


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ai-ml"}


@app.post("/suggest")
def suggest(req: SuggestRequest) -> dict:
    return {
        "input": req.raw_medication,
        "requires_human_review": True,
        "candidates": [],
        "interaction_warnings": [],
        "note": "Phase 0 stub — integrate NLP normalizer + RxNorm/ATC + ML ranker in Phase 4.",
    }
