from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
METRICS_PATH = os.path.join(ROOT, "models", "artifacts", "training_metrics.json")


def load_training_report() -> dict:
    with open(METRICS_PATH, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    print(json.dumps(load_training_report(), indent=2))
