import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model-serving"))

from scorer import score_features


def test_model_scoring_fallback_without_model(monkeypatch):
    import model_loader
    monkeypatch.setattr(model_loader, "_MODEL", None)
    monkeypatch.setenv("MODEL_PATH", "/tmp/not-present-transaction-model.pkl")
    score, name, version, reasons = score_features({"amount": 100})
    assert 0 <= score <= 1
    assert name == "rules_fallback"
    assert "MODEL_NOT_AVAILABLE_RULES_FALLBACK" in reasons
