"""Proof script for ML-backed, non-static predictions."""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.inference import predict_one  # noqa: E402


BASE = {
    "airline": "IndiGo",
    "source_airport": "DEL",
    "destination_airport": "BLR",
    "distance_km": 1740,
    "delay_minutes": 45,
    "departure_delay_minutes": 45,
    "arrival_delay_minutes": 40,
    "cancellation": 0,
    "cancellation_notice_hours": -1,
    "overbooking": 0,
    "denied_boarding": 0,
    "delay_reason": "weather",
    "ticket_price": 6500,
    "flight_time": "morning",
    "day_of_week": 2,
    "passenger_type": "economy",
    "domestic_international": "domestic",
    "weather_condition": "rain",
    "refund_status": "not_requested",
    "alternative_flight_offered": 0,
}


def main() -> None:
    scenarios = {
        "mild_weather_delay": BASE,
        "long_airline_fault_delay": {
            **BASE,
            "delay_minutes": 420,
            "departure_delay_minutes": 400,
            "arrival_delay_minutes": 430,
            "delay_reason": "technical",
            "weather_condition": "clear",
            "ticket_price": 9200,
        },
        "denied_boarding": {
            **BASE,
            "delay_reason": "operational",
            "overbooking": 1,
            "denied_boarding": 1,
            "alternative_flight_offered": 0,
        },
    }
    results = {}
    for name, payload in scenarios.items():
        result = predict_one(payload).to_dict()
        results[name] = {
            "probabilities": result["prediction_probabilities"],
            "eligible": result["eligibility"],
            "amount": result["compensation_amount_inr"],
            "model_used": result["model_used"],
            "trace_id": result["prediction_trace_id"],
            "top_factors": result["top_factors"],
        }
    print(json.dumps(results, indent=2))

    unique_probabilities = {tuple(v["probabilities"].items()) for v in results.values()}
    if len(unique_probabilities) < len(results):
        raise SystemExit("FAILED: probability distributions are static")
    print("PASS: changing inputs changed model probability distributions.")


if __name__ == "__main__":
    main()
