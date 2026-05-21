"""Dual-headed neural estimator used by the compensation training pipeline.

The model uses one shared MLP trunk with two numeric outputs:
  output 0: eligibility probability
  output 1: compensation amount scaled to INR
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler


class DualHeadedDNNRegressor:
    def __init__(self, preprocessor: ColumnTransformer, random_state: int = 42) -> None:
        self.amount_scaler = MinMaxScaler()
        self.pipeline = Pipeline([
            ("preprocess", preprocessor),
            ("model", MLPRegressor(
                hidden_layer_sizes=(96, 48, 24),
                activation="relu",
                solver="adam",
                alpha=0.001,
                learning_rate_init=0.001,
                max_iter=140,
                early_stopping=True,
                validation_fraction=0.12,
                n_iter_no_change=10,
                random_state=random_state,
            )),
        ])

    def fit(self, X: pd.DataFrame, eligibility: Any, amount: Any) -> "DualHeadedDNNRegressor":
        y_cls = np.asarray(eligibility, dtype=float).reshape(-1, 1)
        y_amount = self.amount_scaler.fit_transform(np.asarray(amount, dtype=float).reshape(-1, 1))
        self.pipeline.fit(X, np.hstack([y_cls, y_amount]))
        return self

    def _predict_heads(self, X: pd.DataFrame) -> np.ndarray:
        heads = np.asarray(self.pipeline.predict(X), dtype=float)
        if heads.ndim == 1:
            heads = heads.reshape(1, -1)
        return heads

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        heads = self._predict_heads(X)
        eligible = np.clip(heads[:, 0], 0.001, 0.999)
        return np.column_stack([1.0 - eligible, eligible])

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        heads = self._predict_heads(X)
        amount_scaled = np.clip(heads[:, 1], 0.0, None).reshape(-1, 1)
        return np.clip(self.amount_scaler.inverse_transform(amount_scaled).ravel(), 0.0, None)

    @property
    def named_steps(self) -> dict[str, Any]:
        return self.pipeline.named_steps
