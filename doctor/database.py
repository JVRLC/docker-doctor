import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data" / "errors.json"

def load():
    with open(DATA, encoding="utf8") as f:
        return json.load(f)
