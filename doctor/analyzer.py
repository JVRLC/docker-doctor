"""Detect probable Docker error causes from log text."""

from __future__ import annotations

import re

from .database import Database, get_database
from .parser import extract_exit_codes, tail
from .utils import Diagnosis, Entry


def analyze(text: str, db: Database | None = None, limit: int = 5) -> list[Diagnosis]:
    """Scan a log and return ranked diagnoses by confidence."""
    db = db or get_database()
    scoped = tail(text, 400)
    lowered = scoped.lower()

    results: dict[str, Diagnosis] = {}

    # Explicit exit codes are the strongest signal.
    for code in extract_exit_codes(scoped):
        entry = db.get(code)
        if entry:
            _record(results, entry, 0.95, f"exit code {code}")

    # Pattern matches from the knowledge base.
    for entry in db.entries:
        hits = _pattern_hits(entry, lowered)
        if hits:
            confidence = min(0.6 + 0.15 * hits, 0.92)
            _record(results, entry, confidence, f"{hits} pattern match(es)")

    ordered = sorted(results.values(), key=lambda d: d.confidence, reverse=True)
    return ordered[:limit]


def _pattern_hits(entry: Entry, lowered: str) -> int:
    count = 0
    for pattern in entry.patterns:
        try:
            if re.search(pattern.lower(), lowered):
                count += 1
        except re.error:
            if pattern.lower() in lowered:
                count += 1
    return count


def _record(results: dict[str, Diagnosis], entry: Entry, confidence: float, matched_on: str) -> None:
    """Keep the highest-confidence diagnosis per entry."""
    existing = results.get(entry.code)
    if existing is None or confidence > existing.confidence:
        results[entry.code] = Diagnosis(entry=entry, confidence=confidence, matched_on=matched_on)