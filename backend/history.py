"""
/history  — list and fetch persisted predictions for the authenticated user.

Persistence for new predictions is handled inline in main.py's /predict and
/chat handlers (when a user is authenticated), so this module is read-only.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Prediction, User
from backend.security import get_current_user

router = APIRouter(prefix="/history", tags=["history"])


@router.get("")
def list_history(
    from_: str | None = Query(None, alias="from"),
    to:    str | None = None,
    limit: int = Query(100, ge=1, le=500),
    user:  User = Depends(get_current_user),
    db:    Session = Depends(get_db),
):
    q = db.query(Prediction).filter(Prediction.user_id == user.id)
    if from_:
        q = q.filter(Prediction.timestamp >= datetime.fromisoformat(from_))
    if to:
        q = q.filter(Prediction.timestamp <= datetime.fromisoformat(to))
    rows = q.order_by(Prediction.timestamp.desc()).limit(limit).all()
    return [r.to_dict() for r in rows]


@router.get("/{pred_id}")
def get_one(
    pred_id: int,
    user: User = Depends(get_current_user),
    db:   Session = Depends(get_db),
):
    row = db.get(Prediction, pred_id)
    if not row or row.user_id != user.id:
        raise HTTPException(404, "Prediction not found")
    return row.to_dict()


def persist_prediction(db: Session, user: User, flight: dict, result: dict) -> Prediction:
    row = Prediction(
        user_id=user.id,
        flight_data=flight,
        predicted_amount=result.get("compensation_amount_inr", 0) or 0,
        raw_model_amount=result.get("raw_model_amount_inr", 0)    or 0,
        eligibility=1 if result.get("eligibility") else 0,
        confidence=float(result.get("eligibility_probability") or 0),
        rule_adjustments=result.get("rule_adjustments") or [],
        entitlements=result.get("entitlements") or [],
        dgca_clause=(result.get("dgca_clause") or "")[:100] or None,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
