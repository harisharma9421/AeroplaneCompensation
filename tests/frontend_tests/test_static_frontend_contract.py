from __future__ import annotations

import os


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_frontend_routes_and_services_are_wired():
    app = open(os.path.join(ROOT, "frontend", "src", "App.jsx"), encoding="utf-8").read()
    flights = open(os.path.join(ROOT, "frontend", "src", "pages", "Flights.jsx"), encoding="utf-8").read()
    service = open(os.path.join(ROOT, "frontend", "src", "services", "flightService.js"), encoding="utf-8").read()
    assert 'path="/flights"' in app
    assert "bookFlight" in flights
    assert "/api/booking/book" in service
    assert "/api/analytics/airlines" in service
