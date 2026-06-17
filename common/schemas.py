from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Decision(StrEnum):
    VALID = "VALID"
    REVIEW = "REVIEW"
    DECLINE = "DECLINE"


class TransactionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transaction_id: str = Field(min_length=3, max_length=80)
    customer_id: str = Field(min_length=1, max_length=80)
    account_id: str = Field(min_length=1, max_length=80)
    amount: float = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)
    merchant_id: str = Field(min_length=1, max_length=80)
    merchant_name: str = Field(min_length=1, max_length=200)
    merchant_category: str = Field(min_length=1, max_length=80)
    shop_address: str | None = Field(default=None, max_length=300)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=2, max_length=2)
    pincode: str = Field(min_length=3, max_length=12)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    device_id: str | None = Field(default=None, max_length=120)
    ip_address: str = Field(min_length=3, max_length=64)
    channel: Literal["POS", "WEB", "MOBILE", "ATM", "API"]
    transaction_time: datetime

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, value: str) -> str:
        return value.upper()

    @field_validator("country")
    @classmethod
    def uppercase_country(cls, value: str) -> str:
        return value.upper()

    @field_validator("transaction_time")
    @classmethod
    def ensure_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class ModelScoreRequest(BaseModel):
    transaction: TransactionRequest
    features: dict[str, float | int]
    correlation_id: str


class ModelScoreResponse(BaseModel):
    risk_score: float = Field(ge=0, le=1)
    model_name: str
    model_version: str
    feature_vector: dict[str, float | int]
    scoring_latency_ms: int
    reason_codes: list[str] = []


class ValidationResponse(BaseModel):
    transaction_id: str
    decision: Decision
    risk_score: float = Field(ge=0, le=1)
    risk_band: str
    reason_codes: list[str]
    model_version: str
    rule_version: str
    latency_ms: int
    correlation_id: str
    decision_time: datetime


class KafkaEvent(BaseModel):
    event_type: str
    message_id: str
    correlation_id: str
    transaction_id: str
    event_time: datetime
    payload: dict[str, Any]
