import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model-serving"))
from rules import RULE_VERSION, decision_from_score, rules_score  # noqa: E402,F401
