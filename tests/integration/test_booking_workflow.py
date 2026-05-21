from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_booking_ticket_delay_and_cancellation_flow():
    search = client.get("/api/booking/search", params={"from": "DEL", "to": "BOM", "date": "2026-05-21"})
    assert search.status_code == 200
    flight = search.json()["data"][0]

    booking = client.post(
        "/api/booking/book",
        json={
            "flight_id": flight["id"],
            "passenger_name": "QA Passenger",
            "passenger_email": "qa@example.com",
            "passenger_class": "economy",
        },
    )
    assert booking.status_code == 200
    ticket = booking.json()
    assert len(ticket["pnr"]) == 6
    assert ticket["booking_status"] == "confirmed"

    fetched = client.get(f"/api/booking/ticket/{ticket['pnr']}")
    assert fetched.status_code == 200

    delayed = client.post("/api/booking/simulate-delay", json={"pnr": ticket["pnr"], "delay_minutes": 180, "reason": "technical"})
    assert delayed.status_code == 200
    assert delayed.json()["flight"]["status"] == "delayed"

    cancelled = client.post("/api/booking/simulate-cancellation", json={"pnr": ticket["pnr"], "reason": "operational"})
    assert cancelled.status_code == 200
    assert cancelled.json()["flight"]["status"] == "cancelled"

    history = client.get("/api/booking/history")
    assert any(row["pnr"] == ticket["pnr"] for row in history.json()["data"])
