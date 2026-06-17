from __future__ import annotations

import statistics
import time

from common.feature_engineering import build_features
from common.schemas import TransactionRequest

sample = TransactionRequest(
    transaction_id="TXN-LATENCY",
    customer_id="CUST1",
    account_id="ACC1",
    amount=100,
    currency="USD",
    merchant_id="MRC1",
    merchant_name="QuickMart",
    merchant_category="GROCERY",
    shop_address="1 Main St",
    city="Edison",
    state="NJ",
    country="US",
    pincode="08820",
    latitude=40.5,
    longitude=-74.4,
    device_id="DEV1",
    ip_address="127.0.0.1",
    channel="POS",
    transaction_time="2026-06-16T20:45:18Z",
)

latencies = []
for _ in range(500):
    start = time.perf_counter()
    build_features(sample)
    latencies.append((time.perf_counter() - start) * 1000)
print({"p50": statistics.median(latencies), "p95": statistics.quantiles(latencies, n=20)[18], "p99": statistics.quantiles(latencies, n=100)[98]})
