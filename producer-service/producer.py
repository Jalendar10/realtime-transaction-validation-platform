from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from uuid import uuid4

from aiokafka import AIOKafkaProducer
from fastapi import FastAPI

app = FastAPI(title="Transaction Producer Service")
producer: AIOKafkaProducer | None = None


@app.on_event("startup")
async def startup() -> None:
    global producer
    producer = AIOKafkaProducer(
        bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092"),
        value_serializer=lambda value: json.dumps(value, default=str).encode("utf-8"),
    )
    await producer.start()


@app.on_event("shutdown")
async def shutdown() -> None:
    if producer is not None:
        await producer.stop()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "role": "producer-service"}


@app.post("/v1/produce/sample")
async def produce_sample() -> dict[str, str]:
    if producer is None:
        return {"status": "unavailable"}
    event = {
        "event_type": "transaction.raw",
        "message_id": f"MSG-{uuid4().hex}",
        "correlation_id": f"corr-{uuid4().hex[:12]}",
        "transaction_id": "TXN-PRODUCER-SAMPLE",
        "event_time": datetime.now(timezone.utc).isoformat(),
        "payload": {"source": "producer-service", "sample": True},
    }
    await producer.send_and_wait("transactions.raw", event)
    return {"status": "published", "topic": "transactions.raw", "transaction_id": event["transaction_id"]}
