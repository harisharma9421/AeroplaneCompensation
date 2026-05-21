from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_public_health_and_model_status():
    assert client.get("/health").json() == {"status": "ok"}
    status = client.get("/api/model-status")
    assert status.status_code == 200
    body = status.json()
    assert body["model_loaded_status"] is True
    assert body["validation_roc_auc"] > 0.5


def test_analytics_endpoints_return_data():
    for path in ["/api/analytics/airlines", "/api/analytics/routes", "/api/analytics/explainability", "/api/analytics/admin"]:
        response = client.get(path)
        assert response.status_code == 200


def test_prediction_endpoint_contract():
    payload = {
        "airline": "IndiGo",
        "source_airport": "DEL",
        "destination_airport": "BLR",
        "distance_km": 1740,
        "delay_minutes": 420,
        "delay_reason": "technical",
        "ticket_price": 9200,
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["model_used"]
    assert body["prediction_trace_id"]
    assert "eligible" in body["prediction_probabilities"]
    assert body["rule_adjustments"] == []
