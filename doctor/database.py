import json
from pathlib import Path


DATABASE = Path(__file__).parent.parent / "data" / "errors.json"


def load_errors():
    with open(DATABASE, "r", encoding="utf-8") as file:
        return json.load(file)