from fastapi.testclient import TestClient

from api.main import app
from tests.test_schema import sample


def test_api_validation_response(monkeypatch):
    class FakeIdempotency:
        async def get(self, key):
            return None

        async def save(self, key, response):
            return None

    async def fake_build(txn):
        return {"amount": txn.amount}

    async def fake_validate(txn, features, correlation_id):
        from common.schemas import ValidationResponse
        return ValidationResponse(
            transaction_id=txn.transaction_id,
            decision="VALID",
            risk_score=0.1,
            risk_band="LOW",
            reason_codes=["LOW_RISK_PROFILE"],
            model_version="test",
            rule_version="rules_2026_06_16",
            latency_ms=1,
            correlation_id=correlation_id,
            decision_time="2026-06-16T20:45:18Z",
        )

    async def fake_publish(topic, event, correlation_id):
        return None

    with TestClient(app) as client:
        app.state.features.build = fake_build
        app.state.validation.validate = fake_validate
        app.state.kafka.publish = fake_publish
        app.state.idempotency = FakeIdempotency()
        response = client.post("/v1/transactions/validate", json=sample())
        assert response.status_code == 200
        assert response.json()["decision"] == "VALID"
