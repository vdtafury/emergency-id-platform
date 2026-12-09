from fastapi import FastAPI
from app.api.v1 import emergency, profile

app = FastAPI(
    title="Digital Emergency Identity Platform — Gateway",
    version="0.1.0",
    description="Modular Monolith API Gateway (SRS/SAD v3.0 — Track 06)",
)

app.include_router(emergency.router, tags=["Emergency"])
app.include_router(profile.router, tags=["Federated Profile"])


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "platform-gateway"}
