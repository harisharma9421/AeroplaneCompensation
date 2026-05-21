import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
const client = axios.create({ baseURL: API_BASE, timeout: 25_000 });

let flightProviderConfiguredCache = null;

export async function getFlightsStatus() {
  const { data } = await client.get("/api/flights/status");
  flightProviderConfiguredCache = Boolean(data?.configured);
  return data;
}

export async function isFlightProviderConfigured() {
  if (flightProviderConfiguredCache != null) return flightProviderConfiguredCache;
  try {
    await getFlightsStatus();
  } catch {
    flightProviderConfiguredCache = false;
  }
  return Boolean(flightProviderConfiguredCache);
}

export async function searchAirports(q, { region = "in" } = {}) {
  const { data } = await client.get("/api/flights/airports", {
    params: { q: q.trim(), limit: 12, region },
  });
  return data?.data || [];
}

export async function searchFlights({ from, to, date, max = 10, signal } = {}) {
  const origin = (from || "").toUpperCase().trim();
  const destination = (to || "").toUpperCase().trim();
  if (origin.length !== 3 || destination.length !== 3) {
    throw new Error("Please select valid origin and destination airports (3-letter IATA codes).");
  }
  if (origin === destination) {
    throw new Error("Origin and destination must be different airports.");
  }

  const { data } = await client.get("/api/flights/search", {
    params: {
      from: origin,
      to: destination,
      date: date || undefined,
      max_flights: max,
    },
    signal,
  });
  return mapFlights(data?.data || []);
}

function mapFlights(flights) {
  return flights.map((flight) => ({
    id: flight.id,
    airlineCode: flight.airlineCode,
    airlineName: flight.airlineName,
    flightNumber: flight.flightNumber,
    stops: flight.stops,
    segments: flight.segments,
    departure: flight.departure,
    arrival: flight.arrival,
    durationMinutes: flight.durationMinutes,
    price: flight.price,
    currency: flight.currency,
    source: flight.source || "live",
    provider: flight.provider,
    testMode: flight.testMode,
    market: flight.market,
    domestic: flight.domestic,
    note: flight.note,
    priceNote: flight.priceNote,
    fallback: flight.fallback,
    liveStatus: flight.liveStatus,
    status: flight.status || "scheduled",
  }));
}

export async function bookFlight(payload) {
  const { data } = await client.post("/api/booking/book", payload);
  return data;
}

export async function getBookingHistory() {
  const { data } = await client.get("/api/booking/history");
  return data?.data || [];
}

export async function simulateDelay(payload) {
  const { data } = await client.post("/api/booking/simulate-delay", payload);
  return data;
}

export async function simulateCancellation(payload) {
  const { data } = await client.post("/api/booking/simulate-cancellation", payload);
  return data;
}

export async function getAirlineAnalytics() {
  const { data } = await client.get("/api/analytics/airlines");
  return data?.data || [];
}

export async function getExplainabilityDashboard() {
  const { data } = await client.get("/api/analytics/explainability");
  return data;
}
