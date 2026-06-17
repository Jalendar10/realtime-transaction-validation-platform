from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "local"
    api_key: str = "local-dev-api-key"
    model_serving_url: str = "http://model-serving:8010"
    model_timeout_seconds: float = 0.25
    kafka_bootstrap_servers: str = "kafka:9092"
    redis_url: str = "redis://redis:6379/0"
    mongo_uri: str = "mongodb://root:example@mongodb:27017/transactions?authSource=admin"
    postgres_dsn: str = "postgresql://postgres:postgres@postgres:5432/transactions"
    service_name: str = "transaction-validation-api"


settings = Settings()
