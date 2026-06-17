from __future__ import annotations

import time

from fastapi import FastAPI

from common.schemas import ModelScoreRequest, ModelScoreResponse
from model_loader import load_model
from scorer import score_features

app = FastAPI(title="Transaction Model Serving", version="1.0.0")


@app.on_event("startup")
async def startup() -> None:
    load_model()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/model/score", response_model=ModelScoreResponse)
async def score(request: ModelScoreRequest) -> ModelScoreResponse:
    started = time.perf_counter()
    risk_score, model_name, model_version, reasons = score_features(request.features)
    latency_ms = int((time.perf_counter() - started) * 1000)
    return ModelScoreResponse(
        risk_score=risk_score,
        model_name=model_name,
        model_version=model_version,
        feature_vector=request.features,
        scoring_latency_ms=latency_ms,
        reason_codes=reasons,
    )


@app.post("/v1/model/reload")
async def reload_model() -> dict[str, str | bool]:
    loaded = load_model(force=True)
    return {"reloaded": True, "available": loaded.available, "model_version": loaded.model_version}
