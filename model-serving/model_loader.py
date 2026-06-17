from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib


FEATURE_ORDER = [
    "amount",
    "log_amount",
    "high_amount_flag",
    "very_high_amount_flag",
    "transaction_hour",
    "night_transaction_flag",
    "merchant_risk_keyword_flag",
    "high_risk_pincode_flag",
    "missing_address_flag",
    "missing_geo_flag",
    "channel_hash",
    "customer_hash",
    "merchant_hash",
    "city_state_hash",
    "device_hash",
    "currency_hash",
    "merchant_category_hash",
    "distance_from_customer_home_if_available",
]


@dataclass
class LoadedModel:
    artifact: Any | None
    available: bool
    model_name: str
    model_version: str


_MODEL: LoadedModel | None = None


def model_path() -> Path:
    return Path(os.getenv("MODEL_PATH", "/app/models/transaction_model.pkl"))


def load_model(force: bool = False) -> LoadedModel:
    global _MODEL
    if _MODEL is not None and not force:
        return _MODEL
    path = model_path()
    if path.exists():
        try:
            artifact = joblib.load(path)
            _MODEL = LoadedModel(
                artifact=artifact,
                available=True,
                model_name=artifact.get("model_name", "xgb_lgbm_ensemble"),
                model_version=artifact.get("model_version", "xgb_lgbm_ensemble_v1"),
            )
        except Exception:
            _MODEL = LoadedModel(None, False, "rules_fallback", "rules_fallback_v1")
    else:
        _MODEL = LoadedModel(None, False, "rules_fallback", "rules_fallback_v1")
    return _MODEL
