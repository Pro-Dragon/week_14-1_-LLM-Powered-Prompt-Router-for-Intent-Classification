from __future__ import annotations

from fastapi.testclient import TestClient

from api import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_route_endpoint_returns_expected_shape() -> None:
    client = TestClient(app)
    response = client.post("/route", json={"message": "how do i sort in python?", "threshold": 0.7})
    assert response.status_code == 200
    payload = response.json()
    assert {"intent", "confidence", "final_response"}.issubset(payload.keys())
    assert isinstance(payload["intent"], str)
    assert isinstance(payload["confidence"], float)
    assert isinstance(payload["final_response"], str)
