from pathlib import Path
import json

metrics = Path("models/metrics.json")
print(metrics.read_text() if metrics.exists() else json.dumps({"error": "run make train first"}))
