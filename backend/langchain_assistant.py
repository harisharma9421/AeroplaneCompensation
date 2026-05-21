"""Natural-language layer — Groq (LangChain) with DGCA-grounded fallbacks."""

from __future__ import annotations

import os
from typing import Any

DGCA_CONTEXT = """
You are SkyClaim Assistant for Indian air passengers under DGCA CAR Section-3,
Series M, Part IV (compensation for denied boarding, cancellation, and delay).

Guidelines:
- Answer in clear, practical English; use INR (₹) for money.
- Cite DGCA concepts (e.g. delay thresholds, extraordinary circumstances, refunds).
- If ML prediction data is provided, explain it — do not contradict the model output.
- If flight details are missing, answer from general DGCA passenger rights only.
- Keep answers concise (4–8 sentences) unless the user asks for detail.
- End with a short disclaimer that this is informational, not legal advice.
""".strip()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_API_BASE = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")


def _groq_configured() -> bool:
    return bool(GROQ_API_KEY.strip())


def _groq_complete(system: str, user: str) -> str:
    import httpx

    response = httpx.post(
        f"{GROQ_API_BASE.rstrip('/')}/chat/completions",
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.3,
            "max_tokens": 1024,
        },
        timeout=45.0,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"].strip()


def _run_prompt(system: str, human: str) -> str | None:
    if not _groq_configured():
        return None
    try:
        return _groq_complete(system, human)
    except Exception:
        return None


def chat_general(question: str, flight_context: dict[str, Any] | None = None) -> str:
    """DGCA Q&A without requiring an ML prediction."""
    ctx = ""
    if flight_context:
        ctx = f"\n\nPassenger flight context (if relevant):\n{flight_context}"

    text = _run_prompt(
        DGCA_CONTEXT,
        f"User question: {question}{ctx}\n\nAnswer helpfully for an Indian passenger.",
    )
    if text:
        return text

    return _fallback_general(question, flight_context)


def _fallback_general(question: str, flight_context: dict[str, Any] | None) -> str:
    lines = [
        f"Question: {question}",
        "",
        "Under DGCA CAR 3-M-IV, compensation may apply for long delays, cancellations, "
        "and denied boarding on Indian scheduled flights, subject to extraordinary circumstances "
        "(e.g. severe weather, security, ATC) and notice rules.",
        "",
        "Typical reference points: delays of 2+ hours may trigger care/refunds; "
        "compensation amounts depend on delay length and route (domestic vs international).",
        "Caps and meal/hotel/refund entitlements vary by situation.",
    ]
    if flight_context:
        lines.append("")
        lines.append(f"Your saved flight context: {flight_context}")
    if not _groq_configured():
        lines.append("")
        lines.append(
            "Note: Set GROQ_API_KEY in backend/.env to enable the AI assistant (Groq + LangChain)."
        )
    lines.append("")
    lines.append("Disclaimer: informational only; confirm with the airline and DGCA.")
    return "\n".join(lines)


def _fallback_prediction(result: Any, payload: dict, question: str | None) -> str:
    q = (question or "Why this outcome?").strip()
    lines = [f"Question: {q}", ""]
    if result.eligibility:
        lines.append(
            f"The trained {result.model_used} model predicts likely eligibility "
            f"with probability {result.eligibility_probability:.0%} and estimates "
            f"INR {result.compensation_amount_inr:,}."
        )
    else:
        lines.append(
            f"The trained {result.model_used} model predicts non-eligibility "
            f"with eligible probability {result.eligibility_probability:.0%}."
        )
    if result.top_factors:
        lines.append("Top model factors: " + ", ".join(result.top_factors) + ".")
    if result.entitlements:
        lines.append("Related service assessments: " + ", ".join(result.entitlements) + ".")
    lines.append("")
    lines.append(f"Trace ID: {result.prediction_trace_id}.")
    lines.append(
        "Disclaimer: advisory ML assessment; final handling is with the airline and DGCA."
    )
    return "\n".join(lines)


def _llm_explain(result: Any, payload: dict, question: str | None) -> str | None:
    human = (
        f"Passenger case:\n{payload}\n\n"
        f"Trained ML decision:\n{result.to_dict()}\n\n"
        f"User question: {question or 'Why this outcome?'}\n\n"
        "Write a clear 4-6 sentence explanation. Mention the model, confidence, "
        "estimated amount, and top factors. Do not override the model prediction."
    )
    return _run_prompt(DGCA_CONTEXT, human)


def explain(result: Any, payload: dict, question: str | None = None) -> str:
    try:
        text = _llm_explain(result, payload, question)
        if text:
            return text
    except Exception as exc:  # pragma: no cover
        return _fallback_prediction(result, payload, question) + f"\n\n[LLM note: {exc}]"
    return _fallback_prediction(result, payload, question)
