# Transaction Flow

![End-to-end transaction validation flow](transaction_validation_flow.png)

1. UI posts to `/v1/transactions/validate`.
2. API validates schema and idempotency.
3. API builds features and calls model-serving.
4. API returns decision immediately.
5. API publishes raw, features, validated, and audit events to Kafka.
6. Consumer persists document events to MongoDB.
7. Consumer persists normalized transactions, decisions, predictions, and audit records to Postgres.
8. Airflow and notebooks support offline ETL, feature engineering, training, validation, and model refresh.

Supported transaction channels are `POS`, `WEB`, `MOBILE`, `ATM`, and `API`.
