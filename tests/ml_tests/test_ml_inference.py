from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.inference import ModelNotTrainedError, predict_one
from backend.main import app


VALID_PAYLOAD = {
    "airline": "Vistara",
    "source_airport": "DEL",
    "destination_airport": "BOM",
    "distance_km": 1150,
    "delay_minutes": 300,
    "departure_delay_minutes": 280,
    "arrival_delay_minutes": 315,
    "cancellation": 0,
    "cancellation_notice_hours": -1,
    "overbooking": 0,
    "denied_boarding": 0,
    "delay_reason": "technical",
    "ticket_price": 8500,
    "flight_time": "evening",
    "day_of_week": 4,
    "passenger_type": "economy",
    "domestic_international": "domestic",
    "weather_condition": "clear",
    "refund_status": "not_requested",
    "alternative_flight_offered": 0,
}


def _requires_model():
    try:
        predict_one(VALID_PAYLOAD)
    except ModelNotTrainedError:
        pytest.skip("trained model artifacts are not present")


def test_prediction_contains_ml_traceability_fields():
    _requires_model()
    result = predict_one(VALID_PAYLOAD).to_dict()
    assert result["model_used"]
    assert result["model_type"]
    assert result["prediction_trace_id"]
    assert set(result["prediction_probabilities"]) == {"not_eligible", "eligible"}
    assert result["top_factors"]
    assert result["rule_adjustments"] == []


def test_changing_inputs_changes_probability_distribution():
    _requires_model()
    low_risk = {**VALID_PAYLOAD, "delay_minutes": 20, "departure_delay_minutes": 20, "arrival_delay_minutes": 20, "delay_reason": "weather"}
    high_risk = {**VALID_PAYLOAD, "delay_minutes": 520, "departure_delay_minutes": 510, "arrival_delay_minutes": 530, "delay_reason": "technical"}
    low = predict_one(low_risk).to_dict()["prediction_probabilities"]
    high = predict_one(high_risk).to_dict()["prediction_probabilities"]
    assert low != high
    assert high["eligible"] > low["eligible"]


def test_invalid_impossible_value_is_rejected():
    _requires_model()
    bad = {**VALID_PAYLOAD, "distance_km": -10}
    with pytest.raises(ValueError):
        predict_one(bad)


def test_model_status_endpoint():
    _requires_model()
    client = TestClient(app)
    response = client.get("/api/model-status")
    assert response.status_code == 200
    body = response.json()
    assert body["model_loaded_status"] is True
    assert body["feature_count"] >= 15


def test_predict_endpoint_returns_model_output():
    _requires_model()
    client = TestClient(app)
    response = client.post("/predict", json=VALID_PAYLOAD)
    assert response.status_code == 200
    body = response.json()
    assert body["model_used"]
    assert body["feature_vector"]["delay_minutes"] == float(VALID_PAYLOAD["delay_minutes"])
