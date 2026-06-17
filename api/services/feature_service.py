from __future__ import annotations

import json

import redis.asyncio as redis

from common.feature_engineering import build_features
from common.schemas import TransactionRequest


class FeatureService:
    def __init__(self, redis_client: redis.Redis | None = None):
        self.redis = redis_client

    async def build(self, transaction: TransactionRequest) -> dict[str, float | int]:
        profile = await self._get_customer_profile(transaction.customer_id)
        return build_features(transaction, profile)

    async def _get_customer_profile(self, customer_id: str) -> dict | None:
        if self.redis is None:
            return None
        safe_default = {"home_latitude": 40.5187, "home_longitude": -74.4121}
        try:
            cached = await self.redis.get(f"customer-profile:{customer_id}")
            if cached:
                return json.loads(cached)
            await self.redis.setex(f"customer-profile:{customer_id}", 3600, json.dumps(safe_default))
        except Exception:
            return safe_default
        return safe_default
