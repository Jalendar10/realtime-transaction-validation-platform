from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from uuid import uuid4

from aiokafka import AIOKafkaProducer

logger = logging.getLogger(__name__)


class KafkaPublishService:
    def __init__(self, producer: AIOKafkaProducer | None = None):
        self.producer = producer
        self.publish_failures = 0

    async def publish(self, topic: str, event: dict, correlation_id: str) -> None:
        if self.producer is None:
            logger.warning("kafka_producer_not_configured", extra={"correlation_id": correlation_id})
            return
        for attempt in range(3):
            try:
                await self.producer.send_and_wait(topic, event)
                return
            except Exception:
                self.publish_failures += 1
                logger.exception("kafka_publish_failed", extra={"correlation_id": correlation_id})
                await asyncio.sleep(0.05 * (attempt + 1))
        dlq_event = {
            "event_type": "transaction.dlq",
            "message_id": f"MSG-{uuid4().hex}",
            "correlation_id": correlation_id,
            "event_time": datetime.now(timezone.utc).isoformat(),
            "payload": event,
        }
        try:
            await self.producer.send_and_wait("transactions.dlq", dlq_event)
        except Exception:
            logger.exception("kafka_dlq_publish_failed", extra={"correlation_id": correlation_id})
