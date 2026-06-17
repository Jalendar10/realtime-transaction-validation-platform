from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient


def create_mongo_client(uri: str) -> AsyncIOMotorClient:
    return AsyncIOMotorClient(uri)


async def ensure_indexes(db) -> None:
    for name in ["raw_transactions", "enriched_transactions", "validated_transactions", "dead_letter_events"]:
        collection = db[name]
        await collection.create_index("transaction_id")
        await collection.create_index("customer_id")
        await collection.create_index("correlation_id")
        await collection.create_index("event_time")
        await collection.create_index("decision")
