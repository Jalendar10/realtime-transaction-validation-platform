from __future__ import annotations

import json

import redis.asyncio as redis


class IdempotencyService:
    def __init__(self, redis_client: redis.Redis | None = None, ttl_seconds: int = 900):
        self.redis = redis_client
        self.ttl_seconds = ttl_seconds

    async def get(self, key: str | None) -> dict | None:
        if not key or self.redis is None:
            return None
        try:
            value = await self.redis.get(f"idempotency:{key}")
            return json.loads(value) if value else None
        except Exception:
            return None

    async def save(self, key: str | None, response: dict) -> None:
        if key and self.redis is not None:
            try:
                await self.redis.setex(f"idempotency:{key}", self.ttl_seconds, json.dumps(response, default=str))
            except Exception:
                return None
