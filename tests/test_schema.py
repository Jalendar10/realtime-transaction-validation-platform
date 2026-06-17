import pytest
from pydantic import ValidationError

from common.schemas import TransactionRequest


def sample(**overrides):
    data = {
        "transaction_id": "TXN1",
        "customer_id": "CUST1",
        "account_id": "ACC1",
        "amount": 100,
        "currency": "usd",
        "merchant_id": "MRC1",
        "merchant_name": "QuickMart",
        "merchant_category": "GROCERY",
        "shop_address": "1 Main St",
        "city": "Edison",
        "state": "NJ",
        "country": "us",
        "pincode": "08820",
        "latitude": 40.5,
        "longitude": -74.4,
        "device_id": "DEV1",
        "ip_address": "127.0.0.1",
        "channel": "POS",
        "transaction_time": "2026-06-16T20:45:18Z",
    }
    data.update(overrides)
    return data


def test_schema_normalizes_currency_country():
    txn = TransactionRequest(**sample())
    assert txn.currency == "USD"
    assert txn.country == "US"


def test_schema_rejects_negative_amount():
    with pytest.raises(ValidationError):
        TransactionRequest(**sample(amount=-1))
