from common.feature_engineering import build_features
from tests.test_schema import sample
from common.schemas import TransactionRequest


def test_feature_flags_high_risk_values():
    txn = TransactionRequest(**sample(amount=6000, merchant_name="Crypto Wire Hub", pincode="99999", shop_address="", latitude=None, longitude=None))
    features = build_features(txn)
    assert features["very_high_amount_flag"] == 1
    assert features["merchant_risk_keyword_flag"] == 1
    assert features["high_risk_pincode_flag"] == 1
    assert features["missing_address_flag"] == 1
    assert features["missing_geo_flag"] == 1
