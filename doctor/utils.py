"""Shared data types and paths for the knowledge base."""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass
class Entry:
    """A single knowledge-base entry: an exit code, signal, or known failure."""

    code: str
    title: str
    category: str
    description: str = ""
    signal: str | None = None
    cause: str = ""
    diagnosis: str = ""
    commands: list[str] = field(default_factory=list)
    solutions: list[str] = field(default_factory=list)
    prevention: list[str] = field(default_factory=list)
    documentation: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    patterns: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Entry":
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in known})

    def haystack(self) -> str:
        """Flattened searchable text for fuzzy matching."""
        parts = [self.title, self.description, self.cause, self.category]
        parts += self.tags + self.keywords
        return " ".join(str(p) for p in parts if p).lower()


@dataclass
class Finding:
    """One check result, e.g. from `doctor` or `inspect`."""

    name: str
    status: str  # "ok", "warn", "error", "skip"
    detail: str = ""


@dataclass
class Diagnosis:
    """A ranked guess at which Entry explains a log."""

    entry: Entry
    confidence: float
    matched_on: str
