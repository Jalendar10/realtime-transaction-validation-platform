from __future__ import annotations

import hashlib
import math

from common.schemas import TransactionRequest

RISKY_KEYWORDS = {"casino", "crypto", "wire", "adult", "bet", "gambling", "lottery"}
HIGH_RISK_PINCODES = {"99999", "00000", "12345", "60606"}


def stable_hash(value: str | None, buckets: int = 10_000) -> int:
    if not value:
        return 0
    digest = hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()
    return int(digest[:12], 16) % buckets


def build_features(txn: TransactionRequest, customer_profile: dict | None = None) -> dict[str, float | int]:
    profile = customer_profile or {}
    hour = txn.transaction_time.hour
    merchant_text = f"{txn.merchant_name} {txn.merchant_category}".lower()
    home_lat = profile.get("home_latitude")
    home_lon = profile.get("home_longitude")
    distance = 0.0
    if home_lat is not None and home_lon is not None and txn.latitude is not None and txn.longitude is not None:
        distance = haversine_miles(float(home_lat), float(home_lon), txn.latitude, txn.longitude)
    return {
        "amount": float(txn.amount),
        "log_amount": math.log1p(float(txn.amount)),
        "high_amount_flag": int(txn.amount >= 1_000),
        "very_high_amount_flag": int(txn.amount >= 5_000),
        "transaction_hour": hour,
        "night_transaction_flag": int(hour < 6 or hour >= 23),
        "merchant_risk_keyword_flag": int(any(keyword in merchant_text for keyword in RISKY_KEYWORDS)),
        "high_risk_pincode_flag": int(txn.pincode in HIGH_RISK_PINCODES),
        "missing_address_flag": int(not txn.shop_address or not txn.shop_address.strip()),
        "missing_geo_flag": int(txn.latitude is None or txn.longitude is None),
        "channel_hash": stable_hash(txn.channel),
        "customer_hash": stable_hash(txn.customer_id),
        "merchant_hash": stable_hash(txn.merchant_id),
        "city_state_hash": stable_hash(f"{txn.city}:{txn.state}"),
        "device_hash": stable_hash(txn.device_id),
        "currency_hash": stable_hash(txn.currency),
        "merchant_category_hash": stable_hash(txn.merchant_category),
        "distance_from_customer_home_if_available": float(distance),
    }


def haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 3958.8
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a))
