"""
ORM models mapped 1:1 to database/schema.sql.

We do NOT use Alembic / ddl-auto here; schema.sql is the source of truth.
These classes just give Python a view onto the existing tables.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    JSON, Column, DateTime, ForeignKey, Integer, Numeric, String, Text,
)
from sqlalchemy.dialects.mysql import BIGINT, TINYINT
from sqlalchemy.orm import relationship

from backend.db import Base


class User(Base):
    __tablename__ = "users"

    id            = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    name          = Column(String(120), nullable=False)
    email         = Column(String(190), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role          = Column(String(20),  nullable=False, default="USER")
    created_at    = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at    = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    predictions = relationship("Prediction", back_populates="user", cascade="all, delete-orphan")

    def public(self) -> dict:
        return {"id": self.id, "name": self.name, "email": self.email, "role": self.role}


class Prediction(Base):
    __tablename__ = "predictions"

    id               = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    user_id          = Column(BIGINT(unsigned=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    flight_data      = Column(JSON, nullable=False)
    predicted_amount = Column(Numeric(10, 2), default=0, nullable=False)
    raw_model_amount = Column(Numeric(10, 2), default=0, nullable=False)
    eligibility      = Column(TINYINT(1), default=0, nullable=False)
    confidence       = Column(Numeric(5, 4), default=0, nullable=False)
    rule_adjustments = Column(JSON, nullable=True)
    entitlements     = Column(JSON, nullable=True)
    dgca_clause      = Column(String(100), nullable=True)
    timestamp        = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="predictions")

    def to_dict(self) -> dict:
        return {
            "id":                self.id,
            "timestamp":         self.timestamp.isoformat() + "Z" if self.timestamp else None,
            "flight_data":       self.flight_data,
            "predicted_amount":  float(self.predicted_amount or 0),
            "raw_model_amount":  float(self.raw_model_amount or 0),
            "eligibility":       bool(self.eligibility),
            "confidence":        float(self.confidence or 0),
            "rule_adjustments":  self.rule_adjustments,
            "entitlements":      self.entitlements,
            "dgca_clause":       self.dgca_clause,
        }
