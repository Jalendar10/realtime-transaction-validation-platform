# Realtime Transaction Validation Platform

Production-style end-to-end real-time transaction validation with a sub-second synchronous decision path and asynchronous Kafka persistence path.

![End-to-end real-time transaction validation simulation](docs/transaction_validation_flow.png)

## Architecture

Synchronous UI response path:

```text
UI -> API Gateway/FastAPI -> Feature Builder -> Model Serving -> Decision Engine -> Response
```

Asynchronous event path:

```text
API/Validation Engine -> Kafka Producer -> Kafka Topics -> Consumer -> MongoDB/Postgres/Data Lake
```

Kafka is intentionally outside the blocking UI path. The API returns as soon as schema validation, idempotency, feature building, model scoring, and decision rules complete. Kafka carries raw, feature, validated, audit, and DLQ events for durability, replay, downstream processing, and persistence.

## End-to-End Flow

1. User enters transaction details in the UI.
2. UI sends a JSON request to `POST /v1/transactions/validate`.
3. FastAPI validates the schema and checks the Redis idempotency key.
4. Feature builder creates real-time features from amount, time, merchant, location, channel, customer, device, and pincode details.
5. API calls model-serving synchronously for XGBoost/LightGBM risk scoring.
6. Decision engine maps risk score to `VALID`, `REVIEW`, or `DECLINE`.
7. API returns the decision to the UI in milliseconds.
8. API asynchronously publishes raw, features, validated, and audit events to Kafka.
9. Consumer service writes document-shaped records to MongoDB and normalized records to Postgres.
10. Airflow and notebooks support ETL, feature engineering, model training, retraining, and artifact generation.

## Transaction Types

The `channel` field identifies the transaction type and supports:

- `POS`: card-present point-of-sale purchase
- `WEB`: browser-based ecommerce transaction
- `MOBILE`: mobile app or wallet transaction
- `ATM`: cash withdrawal or ATM activity
- `API`: partner or server-to-server transaction request

Decision thresholds:

| Risk score | Decision |
| --- | --- |
| `0.00 - 0.34` | `VALID` |
| `0.35 - 0.69` | `REVIEW` |
| `0.70 - 1.00` | `DECLINE` |

## Transaction Request Format

Required JSON fields:

| Field | Type | Example | Notes |
| --- | --- | --- | --- |
| `transaction_id` | string | `TXN20260616A001` | Unique transaction identifier |
| `customer_id` | string | `CUST10245` | Customer identifier |
| `account_id` | string | `ACC99881` | Account identifier |
| `amount` | number | `845.75` | Must be greater than zero |
| `currency` | string | `USD` | 3-letter ISO currency |
| `merchant_id` | string | `MRC5567` | Merchant identifier |
| `merchant_name` | string | `QuickMart Edison` | Merchant display name |
| `merchant_category` | string | `GROCERY` | Merchant category |
| `shop_address` | string/null | `173 Oak Tree Rd` | Missing address raises a reason code |
| `city` | string | `Edison` | Transaction city |
| `state` | string | `NJ` | Transaction state/region |
| `country` | string | `US` | 2-letter ISO country |
| `pincode` | string | `08820` | Postal code as a string to preserve leading zeroes |
| `latitude` | number/null | `40.5187` | Missing geo raises a reason code |
| `longitude` | number/null | `-74.4121` | Missing geo raises a reason code |
| `device_id` | string/null | `DEV-98A2` | Missing/unknown device raises a reason code |
| `ip_address` | string | `172.16.10.25` | Request IP/device source |
| `channel` | enum | `POS` | One of `POS`, `WEB`, `MOBILE`, `ATM`, `API` |
| `transaction_time` | datetime | `2026-06-16T20:45:18Z` | ISO-8601 timestamp |

Example payload:

```json
{
  "transaction_id": "TXN20260616A001",
  "customer_id": "CUST10245",
  "account_id": "ACC99881",
  "amount": 845.75,
  "currency": "USD",
  "merchant_id": "MRC5567",
  "merchant_name": "QuickMart Edison",
  "merchant_category": "GROCERY",
  "shop_address": "173 Oak Tree Rd",
  "city": "Edison",
  "state": "NJ",
  "country": "US",
  "pincode": "08820",
  "latitude": 40.5187,
  "longitude": -74.4121,
  "device_id": "DEV-98A2",
  "ip_address": "172.16.10.25",
  "channel": "POS",
  "transaction_time": "2026-06-16T20:45:18Z"
}
```

## Run Locally

```bash
cp .env.example .env
make setup
make train
docker compose up --build
```

Open:

- UI: http://localhost:8000
- API docs: http://localhost:8000/docs
- Model serving: http://localhost:8010/health
- Airflow: http://localhost:8080
- Jupyter: http://localhost:8888

## Commands

```bash
make setup
make train
make test
make run
make down
make logs
```

## CI/CD

GitHub Actions workflow: `.github/workflows/ci.yml`

Pipeline stages:

- install Python 3.11 dependencies
- run pytest
- train the XGBoost/LightGBM model
- upload model artifacts
- validate Docker Compose config
- build the core Docker services

## Sample API Request

```bash
curl -X POST http://localhost:8000/v1/transactions/validate \
  -H "Content-Type: application/json" \
  -H "X-Idempotency-Key: idem-123" \
  -H "X-Correlation-ID: corr-8f92" \
  -d '{"transaction_id":"TXN20260616A001","customer_id":"CUST10245","account_id":"ACC99881","amount":845.75,"currency":"USD","merchant_id":"MRC5567","merchant_name":"QuickMart Edison","merchant_category":"GROCERY","shop_address":"173 Oak Tree Rd","city":"Edison","state":"NJ","country":"US","pincode":"08820","latitude":40.5187,"longitude":-74.4121,"device_id":"DEV-98A2","ip_address":"172.16.10.25","channel":"POS","transaction_time":"2026-06-16T20:45:18Z"}'
```

Expected response includes `transaction_id`, `decision`, `risk_score`, `risk_band`, `reason_codes`, `model_version`, `rule_version`, `latency_ms`, `correlation_id`, and `decision_time`.

## Folder Structure

The repository contains FastAPI API code, standalone producer and consumer services, model-serving, common schemas/utilities, ML scripts, notebooks, Airflow DAGs, SQL and Mongo initialization scripts, tests, docs, and Dockerfiles.

## Training

`make train` generates or loads sample data, builds features, trains XGBoost and LightGBM, evaluates ensemble metrics, and writes:

- `models/transaction_model.pkl`
- `models/metrics.json`

If no model exists, model-serving uses rules fallback and returns `MODEL_NOT_AVAILABLE_RULES_FALLBACK`.

## Security Notes

JWT validation is expected at the gateway or can be added as FastAPI middleware. API key support is included through `API_KEY`. Use mTLS between services in production. PII masking helper lives in `api/services/persistence_service.py`. Secrets are environment-driven; `.env.example` contains only local Docker defaults.

## Observability

`GET /metrics` exposes Prometheus-style request count, latency, decision counts, Kafka publish failures, and consumer lag placeholder. Logs are structured JSON with correlation IDs.

## Scaling Notes

Scale API and model-serving horizontally behind a load balancer. Use managed Kafka with replication, partition topics by transaction or customer ID, deploy Redis as a highly available online cache, and use managed Postgres/MongoDB with backups and monitoring.

## Future Enhancements

Add a real feature store, online/offline feature parity checks, schema registry contracts, request-reply Kafka mode for special workflows, model registry promotion, canary model deployment, JWT middleware, mTLS sidecars, OpenTelemetry traces, and real customer profile services.
