from __future__ import annotations

from common import reason_codes as rc

RULE_VERSION = "rules_2026_06_16"


def rules_score(features: dict[str, float | int]) -> tuple[float, list[str]]:
    score = 0.05
    reasons: list[str] = []
    if features.get("high_amount_flag"):
        score += 0.18
        reasons.append(rc.HIGH_AMOUNT)
    if features.get("very_high_amount_flag"):
        score += 0.32
        reasons.append(rc.VERY_HIGH_AMOUNT)
    if features.get("merchant_risk_keyword_flag"):
        score += 0.25
        reasons.append(rc.RISKY_MERCHANT_KEYWORD)
    if features.get("high_risk_pincode_flag"):
        score += 0.18
        reasons.append(rc.HIGH_RISK_PINCODE)
    if features.get("night_transaction_flag"):
        score += 0.12
        reasons.append(rc.ODD_HOUR_TRANSACTION)
    if features.get("missing_address_flag"):
        score += 0.08
        reasons.append(rc.MISSING_SHOP_ADDRESS)
    if features.get("missing_geo_flag"):
        score += 0.08
        reasons.append(rc.MISSING_GEO_LOCATION)
    if not features.get("device_hash"):
        score += 0.08
        reasons.append(rc.UNKNOWN_DEVICE)
    if float(features.get("distance_from_customer_home_if_available", 0)) > 500:
        score += 0.12
        reasons.append(rc.UNUSUAL_CITY_STATE)
    score = min(max(score, 0.0), 1.0)
    if score >= 0.70:
        reasons.append(rc.MODEL_SCORE_HIGH)
    elif score >= 0.35:
        reasons.append(rc.MODEL_SCORE_MEDIUM)
    elif not reasons:
        reasons.append(rc.LOW_RISK_PROFILE)
    return round(score, 4), dedupe(reasons)


def decision_from_score(score: float) -> tuple[str, str]:
    if score < 0.35:
        return "VALID", "LOW"
    if score < 0.70:
        return "REVIEW", "MEDIUM"
    return "DECLINE", "HIGH"


def dedupe(values: list[str]) -> list[str]:
    seen = set()
    out = []
    for value in values:
        if value not in seen:
            out.append(value)
            seen.add(value)
    return out
