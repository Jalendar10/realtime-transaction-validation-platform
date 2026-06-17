from __future__ import annotations

import asyncio
import json
import os

import asyncpg
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from motor.motor_asyncio import AsyncIOMotorClient

TOPICS = ["transactions.raw", "transactions.features", "transactions.validated", "transactions.audit"]


async def persist_mongo(db, event: dict) -> None:
    event_type = event.get("event_type")
    if event_type == "transaction.raw":
        await db.raw_transactions.update_one({"transaction_id": event["transaction_id"]}, {"$set": event}, upsert=True)
    elif event_type == "transaction.features":
        await db.enriched_transactions.update_one({"transaction_id": event["transaction_id"]}, {"$set": event}, upsert=True)
    elif event_type == "transaction.validated":
        await db.validated_transactions.update_one({"transaction_id": event["transaction_id"]}, {"$set": event}, upsert=True)


async def persist_postgres(pool, event: dict) -> None:
    event_type = event.get("event_type")
    payload = event.get("payload", {})
    async with pool.acquire() as conn:
        if event_type in {"transaction.raw", "transaction.features"}:
            txn = payload.get("transaction", payload)
            await conn.execute(
                """
                insert into transactions(transaction_id, customer_id, account_id, amount, currency, merchant_id, merchant_name, merchant_category,
                shop_address, city, state, country, pincode, latitude, longitude, device_id, ip_address, channel, transaction_time)
                values($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19)
                on conflict(transaction_id) do update set amount=excluded.amount
                """,
                txn["transaction_id"], txn["customer_id"], txn["account_id"], float(txn["amount"]), txn["currency"], txn["merchant_id"],
                txn["merchant_name"], txn["merchant_category"], txn.get("shop_address"), txn["city"], txn["state"], txn["country"],
                txn["pincode"], txn.get("latitude"), txn.get("longitude"), txn.get("device_id"), txn["ip_address"], txn["channel"], txn["transaction_time"],
            )
        elif event_type == "transaction.validated":
            await conn.execute(
                """
                insert into transaction_decisions(transaction_id, decision, risk_score, risk_band, reason_codes, model_version, rule_version, latency_ms, correlation_id, decision_time)
                values($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)
                """,
                payload["transaction_id"], payload["decision"], float(payload["risk_score"]), payload["risk_band"], payload["reason_codes"],
                payload["model_version"], payload["rule_version"], int(payload["latency_ms"]), payload["correlation_id"], payload["decision_time"],
            )
            await conn.execute(
                """
                insert into model_predictions(transaction_id, model_name, model_version, feature_vector, risk_score, scoring_latency_ms)
                values($1,$2,$3,$4,$5,$6)
                """,
                payload["transaction_id"], "xgb_lgbm_ensemble", payload["model_version"], json.dumps({}), float(payload["risk_score"]), 0,
            )
        await conn.execute(
            "insert into transaction_audit_log(transaction_id, event_type, event_payload) values($1,$2,$3)",
            event.get("transaction_id", "unknown"), event_type, json.dumps(event),
        )


async def main() -> None:
    bootstrap = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
    mongo = AsyncIOMotorClient(os.getenv("MONGO_URI", "mongodb://root:example@mongodb:27017/transactions?authSource=admin"))
    db = mongo.get_default_database()
    pool = await asyncpg.create_pool(os.getenv("POSTGRES_DSN", "postgresql://postgres:postgres@postgres:5432/transactions"))
    consumer = AIOKafkaConsumer(*TOPICS, bootstrap_servers=bootstrap, group_id="transaction-persistence", value_deserializer=lambda b: json.loads(b.decode()))
    producer = AIOKafkaProducer(bootstrap_servers=bootstrap, value_serializer=lambda v: json.dumps(v, default=str).encode())
    await consumer.start()
    await producer.start()
    try:
        async for msg in consumer:
            try:
                await persist_mongo(db, msg.value)
                await persist_postgres(pool, msg.value)
            except Exception as exc:
                await db.dead_letter_events.insert_one({"event": msg.value, "error": str(exc)})
                await producer.send_and_wait("transactions.dlq", {"event_type": "transaction.dlq", "payload": msg.value, "error": str(exc)})
    finally:
        await consumer.stop()
        await producer.stop()
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main())
