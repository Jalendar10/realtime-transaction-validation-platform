from common.feature_engineering import build_features
from common.schemas import TransactionRequest
from model_serving_rules import decision_from_score, rules_score
from tests.test_schema import sample


def test_decision_thresholds():
    assert decision_from_score(0.34)[0] == "VALID"
    assert decision_from_score(0.35)[0] == "REVIEW"
    assert decision_from_score(0.70)[0] == "DECLINE"


def test_rules_decline_risky_transaction():
    txn = TransactionRequest(**sample(amount=7000, merchant_name="Casino Crypto Wire", pincode="99999", transaction_time="2026-06-16T02:45:18Z"))
    score, reasons = rules_score(build_features(txn))
    assert score >= 0.70
    assert "VERY_HIGH_AMOUNT" in reasons
