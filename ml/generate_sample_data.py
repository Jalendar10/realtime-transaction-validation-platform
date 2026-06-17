from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd


def generate(n: int = 2500) -> pd.DataFrame:
    rows = []
    categories = ["GROCERY", "FUEL", "TRAVEL", "ELECTRONICS", "DINING", "CRYPTO"]
    for i in range(n):
        risky = random.random() < 0.16
        amount = round(random.lognormvariate(5.2 if risky else 4.7, 1.0), 2)
        hour = random.choice([1, 2, 23]) if risky and random.random() < 0.35 else random.randint(7, 22)
        dt = datetime.now(timezone.utc).replace(hour=hour, minute=random.randint(0, 59), second=0, microsecond=0) - timedelta(days=random.randint(0, 30))
        merchant_name = random.choice(["QuickMart Edison", "Metro Fuel", "Apex Electronics", "Crypto Wire Hub" if risky else "Town Cafe"])
        pincode = random.choice(["99999", "12345"]) if risky and random.random() < 0.25 else random.choice(["08820", "10001", "30301", "94105"])
        label = int(risky or amount > 4500 or "Crypto" in merchant_name or pincode in {"99999", "12345"})
        rows.append({
            "transaction_id": f"TXN{i:07d}",
            "customer_id": f"CUST{random.randint(10000, 99999)}",
            "account_id": f"ACC{random.randint(10000, 99999)}",
            "amount": amount,
            "currency": "USD",
            "merchant_id": f"MRC{random.randint(1000, 9999)}",
            "merchant_name": merchant_name,
            "merchant_category": random.choice(categories),
            "shop_address": "" if risky and random.random() < 0.15 else "173 Oak Tree Rd",
            "city": random.choice(["Edison", "New York", "Atlanta", "San Francisco"]),
            "state": random.choice(["NJ", "NY", "GA", "CA"]),
            "country": "US",
            "pincode": pincode,
            "latitude": 40.5187,
            "longitude": -74.4121,
            "device_id": "" if risky and random.random() < 0.12 else f"DEV-{random.randint(1000, 9999)}",
            "ip_address": f"172.16.{random.randint(0, 255)}.{random.randint(1, 254)}",
            "channel": random.choice(["POS", "WEB", "MOBILE", "ATM", "API"]),
            "transaction_time": dt.isoformat().replace("+00:00", "Z"),
            "fraud_label": label,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = Path("data")
    out.mkdir(exist_ok=True)
    df = generate()
    df.to_csv(out / "sample_transactions.csv", index=False)
    with (out / "sample_transactions.jsonl").open("w", encoding="utf-8") as fh:
        for row in df.to_dict(orient="records"):
            fh.write(json.dumps(row) + "\n")
    print(f"wrote {len(df)} rows")
