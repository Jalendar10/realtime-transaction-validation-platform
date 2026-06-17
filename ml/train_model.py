from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import auc, confusion_matrix, f1_score, precision_score, recall_score, roc_curve
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

from common.feature_engineering import build_features
from common.schemas import TransactionRequest
from model_loader_bridge import FEATURE_ORDER


def load_data() -> pd.DataFrame:
    path = Path("data/sample_transactions.csv")
    if not path.exists():
        from generate_sample_data import generate
        df = generate()
        path.parent.mkdir(exist_ok=True)
        df.to_csv(path, index=False)
        return df
    df = pd.read_csv(
        path,
        dtype={
            "transaction_id": str,
            "customer_id": str,
            "account_id": str,
            "currency": str,
            "merchant_id": str,
            "merchant_name": str,
            "merchant_category": str,
            "shop_address": str,
            "city": str,
            "state": str,
            "country": str,
            "pincode": str,
            "device_id": str,
            "ip_address": str,
            "channel": str,
            "transaction_time": str,
        },
    )
    if len(df) < 100:
        from generate_sample_data import generate
        df = generate()
        df.to_csv(path, index=False)
    return df


def to_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in df.to_dict(orient="records"):
        label = row.pop("fraud_label")
        row = {key: (None if pd.isna(value) else value) for key, value in row.items()}
        txn = TransactionRequest(**row)
        features = build_features(txn)
        features["fraud_label"] = label
        rows.append(features)
    return pd.DataFrame(rows)


def main() -> None:
    df = to_feature_frame(load_data())
    x = df[FEATURE_ORDER]
    y = df["fraud_label"]
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.25, stratify=y, random_state=42)
    xgb = XGBClassifier(n_estimators=80, max_depth=4, learning_rate=0.08, eval_metric="logloss", random_state=42)
    lgbm = LGBMClassifier(n_estimators=80, max_depth=4, learning_rate=0.08, random_state=42)
    xgb.fit(x_train, y_train)
    lgbm.fit(x_train, y_train)
    scores = (xgb.predict_proba(x_test)[:, 1] + lgbm.predict_proba(x_test)[:, 1]) / 2
    preds = (scores >= 0.5).astype(int)
    fpr, tpr, _ = roc_curve(y_test, scores)
    metrics = {
        "auc": float(auc(fpr, tpr)),
        "precision": float(precision_score(y_test, preds, zero_division=0)),
        "recall": float(recall_score(y_test, preds, zero_division=0)),
        "f1": float(f1_score(y_test, preds, zero_division=0)),
        "confusion_matrix": confusion_matrix(y_test, preds).tolist(),
    }
    Path("models").mkdir(exist_ok=True)
    joblib.dump({"xgb_model": xgb, "lgbm_model": lgbm, "model_name": "xgb_lgbm_ensemble", "model_version": "xgb_lgbm_ensemble_v1"}, "models/transaction_model.pkl")
    Path("models/metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
