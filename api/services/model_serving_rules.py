import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
MODEL_SERVING_DIR = root / "model-serving"
if not MODEL_SERVING_DIR.exists():
    MODEL_SERVING_DIR = Path(__file__).resolve().parents[2] / "model-serving"
sys.path.insert(0, str(MODEL_SERVING_DIR))
from rules import RULE_VERSION, decision_from_score, rules_score  # noqa: E402,F401
