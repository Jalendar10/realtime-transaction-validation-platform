import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "model-serving"))
from model_loader import FEATURE_ORDER  # noqa: E402,F401
