"""Extract exit-code and log signals from raw Docker output."""

from __future__ import annotations

import re

_EXIT_CODE_RE = re.compile(
    r"exit(?:ed)?(?:\s+with)?\s*code\s*[:=]?\s*(\d{1,3})|exited\s*\(\s*(\d{1,3})\s*\)",
    re.IGNORECASE,
)


def extract_exit_codes(text: str) -> list[str]:
    """Pull plausible exit codes mentioned in a log."""
    codes = []
    for match in _EXIT_CODE_RE.finditer(text):
        codes.append(match.group(1) or match.group(2))
    return codes


def tail(text: str, n_lines: int) -> str:
    """Return the last n_lines of text."""
    lines = text.splitlines()
    return "\n".join(lines[-n_lines:])
