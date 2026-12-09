from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health() -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_emergency_scan_level_0_vs_level_1() -> None:
    r0 = client.get("/e/demo-token-001")
    assert r0.status_code == 200
    assert r0.json()["access_level"] == 0
    assert "blood_type" not in r0.json()

    r1 = client.get("/e/demo-token-001", headers={"x-responder-role": "paramedic"})
    assert r1.status_code == 200
    assert r1.json()["access_level"] == 1
    assert r1.json()["blood_type"] == "O+"


def test_unknown_token_returns_uniform_404() -> None:
    resp = client.get("/e/does-not-exist")
    assert resp.status_code == 404
