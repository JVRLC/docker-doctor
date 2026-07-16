"""Case-insensitive fuzzy search across the knowledge base."""

from __future__ import annotations

from rapidfuzz import fuzz

from .database import Database, get_database
from .utils import Entry


def search(
    query: str,
    db: Database | None = None,
    limit: int = 10,
    min_score: float = 72.0,
) -> list[tuple[Entry, float]]:
    """Return entries ranked by fuzzy relevance to the query."""
    db = db or get_database()
    q = query.strip().lower()
    if not q:
        return []

    scored: list[tuple[Entry, float]] = []
    for entry in db.entries:
        score = _score(q, entry)
        if score >= min_score:
            scored.append((entry, score))

    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:limit]


def _score(q: str, entry: Entry) -> float:
    """Blend exact code hits, keyword hits, and fuzzy text similarity."""
    if q == entry.code.lower():
        return 100.0

    keyword_hit = any(q in kw.lower() or kw.lower() in q for kw in entry.keywords + entry.tags)
    substring_hit = q in entry.haystack()
    fuzzy = fuzz.partial_ratio(q, entry.haystack())

    score = fuzzy
    if substring_hit:
        score = max(score, 90.0)
    if keyword_hit:
        score = max(score, 95.0)
    return score