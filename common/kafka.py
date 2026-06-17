from __future__ import annotations

import json
from typing import Any

from aiokafka import AIOKafkaProducer


def json_serializer(value: dict[str, Any]) -> bytes:
    return json.dumps(value, default=str).encode("utf-8")


async def create_producer(bootstrap_servers: str) -> AIOKafkaProducer:
    producer = AIOKafkaProducer(bootstrap_servers=bootstrap_servers, value_serializer=json_serializer)
    try:
        await producer.start()
    except Exception:
        await producer.stop()
        raise
    return producer
