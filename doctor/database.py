"""Load the JSON knowledge base into an in-memory index."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .utils import DATA_DIR, Entry

DATA_FILES = [
    "exit_codes.json",
    "signals.json",
    "build_errors.json",
    "registry.json",
    "filesystem.json",
    "containerd.json",
    "compose.json",
]


class Database:
    """In-memory collection of knowledge base entries with fast lookup."""

    def __init__(self, entries: list[Entry]):
        self.entries = entries
        self._by_code: dict[str, Entry] = {}
        for entry in entries:
            self._by_code[entry.code.lower()] = entry

    @classmethod
    def load(cls, data_dir: Path = DATA_DIR) -> "Database":
        entries: list[Entry] = []
        for name in DATA_FILES:
            path = data_dir / name
            if not path.exists():
                continue
            raw = json.loads(path.read_text(encoding="utf-8"))
            entries.extend(Entry.from_dict(item) for item in raw)
        return cls(entries)

    def get(self, code: str) -> Entry | None:
        """Look up an entry by exact code or signal name, case-insensitive."""
        return self._by_code.get(str(code).strip().lower())

    def by_category(self, category: str) -> list[Entry]:
        return [e for e in self.entries if e.category == category]

    def __len__(self) -> int:
        return len(self.entries)


@lru_cache(maxsize=1)
def get_database() -> Database:
    """Return a process-wide cached database instance."""
    return Database.load()