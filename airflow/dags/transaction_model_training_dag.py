from __future__ import annotations

from datetime import datetime

from airflow.decorators import dag, task


@dag(schedule="@daily", start_date=datetime(2026, 6, 16), catchup=False, tags=["transactions", "ml"])
def transaction_model_training_dag():
    @task
    def extract_training_data(): return "data/sample_transactions.csv"
    @task
    def validate_data_quality(path: str): return path
    @task
    def build_features(path: str): return path
    @task
    def train_xgboost(path: str): return "xgb_candidate"
    @task
    def train_lightgbm(path: str): return "lgbm_candidate"
    @task
    def evaluate_models(xgb: str, lgbm: str): return {"xgb": xgb, "lgbm": lgbm, "auc": 0.90}
    @task
    def compare_with_current_model(metrics: dict): return metrics["auc"] >= 0.85
    @task
    def save_model_artifact(approved: bool): return "models/transaction_model.pkl" if approved else "current_model_retained"
    @task
    def write_model_metrics(artifact: str): return {"artifact": artifact}
    @task
    def notify_completion(metrics: dict): print(metrics)

    raw = extract_training_data()
    valid = validate_data_quality(raw)
    features = build_features(valid)
    xgb = train_xgboost(features)
    lgbm = train_lightgbm(features)
    metrics = evaluate_models(xgb, lgbm)
    approved = compare_with_current_model(metrics)
    artifact = save_model_artifact(approved)
    notify_completion(write_model_metrics(artifact))


transaction_model_training_dag()
