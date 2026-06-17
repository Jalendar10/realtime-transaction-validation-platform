from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Header, HTTPException, Request

from common.config import settings
from common.schemas import TransactionRequest, ValidationResponse
from services.validation_service import new_message_id

router = APIRouter(prefix="/v1/transactions", tags=["transactions"])


def require_api_key(x_api_key: str | None) -> None:
    if settings.api_key and settings.app_env != "local" and x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="invalid api key")


@router.post("/validate", response_model=ValidationResponse)
async def validate_transaction(
    transaction: TransactionRequest,
    request: Request,
    x_idempotency_key: str | None = Header(default=None),
    x_correlation_id: str | None = Header(default=None),
    x_api_key: str | None = Header(default=None),
) -> ValidationResponse:
    require_api_key(x_api_key)
    correlation_id = x_correlation_id or f"corr-{uuid4().hex[:12]}"
    cached = await request.app.state.idempotency.get(x_idempotency_key)
    if cached:
        return ValidationResponse(**cached)
    request.app.state.metrics["requests_total"] += 1
    features = await request.app.state.features.build(transaction)
    response = await request.app.state.validation.validate(transaction, features, correlation_id)
    request.app.state.metrics[f"decision_{response.decision.value.lower()}"] += 1
    request.app.state.metrics["last_request_latency_ms"] = response.latency_ms
    await request.app.state.idempotency.save(x_idempotency_key, response.model_dump(mode="json"))
    raw_event = {
        "event_type": "transaction.raw",
        "message_id": new_message_id(),
        "correlation_id": correlation_id,
        "transaction_id": transaction.transaction_id,
        "event_time": datetime.now(timezone.utc).isoformat(),
        "payload": transaction.model_dump(mode="json"),
    }
    feature_event = {
        "event_type": "transaction.features",
        "message_id": new_message_id(),
        "correlation_id": correlation_id,
        "transaction_id": transaction.transaction_id,
        "event_time": datetime.now(timezone.utc).isoformat(),
        "payload": {"transaction": transaction.model_dump(mode="json"), "features": features},
    }
    validated_event = {
        "event_type": "transaction.validated",
        "message_id": new_message_id(),
        "correlation_id": correlation_id,
        "transaction_id": transaction.transaction_id,
        "decision": response.decision.value,
        "risk_score": response.risk_score,
        "reason_codes": response.reason_codes,
        "model_version": response.model_version,
        "latency_ms": response.latency_ms,
        "decision_time": response.decision_time.isoformat(),
        "payload": response.model_dump(mode="json"),
    }
    await request.app.state.kafka.publish("transactions.raw", raw_event, correlation_id)
    await request.app.state.kafka.publish("transactions.features", feature_event, correlation_id)
    await request.app.state.kafka.publish("transactions.validated", validated_event, correlation_id)
    await request.app.state.kafka.publish("transactions.audit", {"event_type": "transaction.audit", "message_id": new_message_id(), "correlation_id": correlation_id, "transaction_id": transaction.transaction_id, "event_time": datetime.now(timezone.utc).isoformat(), "payload": validated_event}, correlation_id)
    return response


@router.get("/{transaction_id}")
async def get_transaction(transaction_id: str, request: Request) -> dict:
    pool = getattr(request.app.state, "pg_pool", None)
    if pool is None:
        raise HTTPException(status_code=503, detail="postgres unavailable")
    async with pool.acquire() as conn:
        row = await conn.fetchrow("select * from transactions where transaction_id=$1", transaction_id)
    if row is None:
        raise HTTPException(status_code=404, detail="transaction not found")
    return dict(row)


@router.get("/{transaction_id}/audit")
async def get_audit(transaction_id: str, request: Request) -> dict:
    pool = getattr(request.app.state, "pg_pool", None)
    if pool is None:
        raise HTTPException(status_code=503, detail="postgres unavailable")
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "select audit_id, event_type, event_payload, created_at from transaction_audit_log where transaction_id=$1 order by created_at desc limit 100",
            transaction_id,
        )
    return {"transaction_id": transaction_id, "events": [dict(row) for row in rows]}
