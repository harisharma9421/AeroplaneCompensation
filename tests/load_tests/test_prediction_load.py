from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from backend.inference import predict_one


PAYLOAD = {
    "airline": "IndiGo",
    "source_airport": "DEL",
    "destination_airport": "BLR",
    "distance_km": 1740,
    "delay_minutes": 240,
    "delay_reason": "technical",
    "ticket_price": 6500,
}


def test_prediction_load_smoke():
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: predict_one(PAYLOAD).to_dict(), range(12)))
    assert len(results) == 12
    assert all(r["prediction_trace_id"] for r in results)
