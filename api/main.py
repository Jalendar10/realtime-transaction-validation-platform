from __future__ import annotations

from collections import defaultdict
from contextlib import asynccontextmanager
from pathlib import Path

import redis.asyncio as redis
import asyncpg
from fastapi import FastAPI
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles

from common.config import settings
from common.kafka import create_producer
from common.logging import configure_logging
from routes.health import router as health_router
from routes.transactions import router as transactions_router
from services.feature_service import FeatureService
from services.idempotency_service import IdempotencyService
from services.kafka_publish_service import KafkaPublishService
from services.validation_service import ValidationService

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    try:
        producer = await create_producer(settings.kafka_bootstrap_servers)
    except Exception:
        producer = None
    try:
        pg_pool = await asyncpg.create_pool(settings.postgres_dsn, min_size=1, max_size=3)
    except Exception:
        pg_pool = None
    app.state.redis = redis_client
    app.state.pg_pool = pg_pool
    app.state.features = FeatureService(redis_client)
    app.state.idempotency = IdempotencyService(redis_client)
    app.state.validation = ValidationService()
    app.state.kafka = KafkaPublishService(producer)
    app.state.metrics = defaultdict(int)
    yield
    if producer is not None:
        await producer.stop()
    if pg_pool is not None:
        await pg_pool.close()
    await redis_client.aclose()


app = FastAPI(title="Realtime Transaction Validation Platform", version="1.0.0", lifespan=lifespan)
app.include_router(health_router)
app.include_router(transactions_router)
UI_DIR = Path(__file__).resolve().parent / "ui"
app.mount("/static", StaticFiles(directory=UI_DIR), name="static")


@app.get("/")
async def ui() -> FileResponse:
    return FileResponse(UI_DIR / "index.html")


@app.get("/metrics")
async def metrics() -> PlainTextResponse:
    values = app.state.metrics
    body = "\n".join(
        [
            f"transaction_requests_total {values['requests_total']}",
            f"transaction_request_latency_ms {values['last_request_latency_ms']}",
            f"transaction_decisions_total{{decision=\"VALID\"}} {values['decision_valid']}",
            f"transaction_decisions_total{{decision=\"REVIEW\"}} {values['decision_review']}",
            f"transaction_decisions_total{{decision=\"DECLINE\"}} {values['decision_decline']}",
            f"kafka_publish_failures_total {app.state.kafka.publish_failures}",
            "consumer_lag_records 0",
        ]
    )
    return PlainTextResponse(body + "\n")


@app.post("/v1/model/reload")
async def reload_model() -> dict:
    return {"accepted": True, "note": "call model-serving /v1/model/reload in production deployment"}
