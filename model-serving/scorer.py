from __future__ import annotations

import numpy as np

from common import reason_codes as rc
from model_loader import FEATURE_ORDER, load_model
from rules import rules_score


def score_features(features: dict[str, float | int]) -> tuple[float, str, str, list[str]]:
    loaded = load_model()
    if not loaded.available or loaded.artifact is None:
        score, reasons = rules_score(features)
        return score, loaded.model_name, loaded.model_version, [*reasons, rc.MODEL_NOT_AVAILABLE_RULES_FALLBACK]

    vector = np.array([[float(features.get(name, 0)) for name in FEATURE_ORDER]])
    xgb = loaded.artifact.get("xgb_model")
    lgbm = loaded.artifact.get("lgbm_model")
    scores = []
    if xgb is not None:
        scores.append(float(xgb.predict_proba(vector)[0][1]))
    if lgbm is not None:
        scores.append(float(lgbm.predict_proba(vector)[0][1]))
    if not scores:
        score, reasons = rules_score(features)
        return score, loaded.model_name, loaded.model_version, [*reasons, rc.MODEL_NOT_AVAILABLE_RULES_FALLBACK]
    score = round(float(np.mean(scores)), 4)
    _, reasons = rules_score(features)
    if score >= 0.70:
        reasons.append(rc.MODEL_SCORE_HIGH)
    elif score >= 0.35:
        reasons.append(rc.MODEL_SCORE_MEDIUM)
    elif not reasons:
        reasons.append(rc.LOW_RISK_PROFILE)
    return score, loaded.model_name, loaded.model_version, list(dict.fromkeys(reasons))
