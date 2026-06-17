from __future__ import annotations

import asyncio
import time
from datetime import datetime, timezone
from uuid import uuid4

import httpx

from common import reason_codes as rc
from common.config import settings
from common.schemas import ModelScoreRequest, TransactionRequest, ValidationResponse
from model_serving_rules import decision_from_score, rules_score, RULE_VERSION


class ModelCircuitBreaker:
    def __init__(self, threshold: int = 3):
        self.threshold = threshold
        self.failures = 0
        self.open_until = 0.0

    def allow(self) -> bool:
        return time.monotonic() >= self.open_until

    def success(self) -> None:
        self.failures = 0
        self.open_until = 0.0

    def failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.open_until = time.monotonic() + 10


class ValidationService:
    def __init__(self):
        self.breaker = ModelCircuitBreaker()

    async def validate(self, txn: TransactionRequest, features: dict[str, float | int], correlation_id: str) -> ValidationResponse:
        started = time.perf_counter()
        model_response = await self._score(txn, features, correlation_id)
        decision, band = decision_from_score(model_response["risk_score"])
        latency_ms = int((time.perf_counter() - started) * 1000)
        return ValidationResponse(
            transaction_id=txn.transaction_id,
            decision=decision,
            risk_score=model_response["risk_score"],
            risk_band=band,
            reason_codes=list(dict.fromkeys(model_response["reason_codes"])),
            model_version=model_response["model_version"],
            rule_version=RULE_VERSION,
            latency_ms=latency_ms,
            correlation_id=correlation_id,
            decision_time=datetime.now(timezone.utc),
        )

    async def _score(self, txn: TransactionRequest, features: dict[str, float | int], correlation_id: str) -> dict:
        if not self.breaker.allow():
            score, reasons = rules_score(features)
            return {"risk_score": score, "model_version": "rules_fallback_v1", "reason_codes": [*reasons, rc.MODEL_NOT_AVAILABLE_RULES_FALLBACK]}
        try:
            async with httpx.AsyncClient(timeout=settings.model_timeout_seconds) as client:
                payload = ModelScoreRequest(transaction=txn, features=features, correlation_id=correlation_id).model_dump(mode="json")
                response = await client.post(f"{settings.model_serving_url}/v1/model/score", json=payload)
                response.raise_for_status()
                self.breaker.success()
                return response.json()
        except (httpx.HTTPError, asyncio.TimeoutError):
            self.breaker.failure()
            score, reasons = rules_score(features)
            return {"risk_score": score, "model_version": "rules_fallback_v1", "reason_codes": [*reasons, rc.MODEL_NOT_AVAILABLE_RULES_FALLBACK]}


def new_message_id() -> str:
    return f"MSG-{uuid4().hex}"
