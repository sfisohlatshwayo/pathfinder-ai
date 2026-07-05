"""PII detection and redaction.

A dependency-free, regex-based filter used to scrub personally identifiable
information from text before it is logged or sent to external services. It is
intentionally conservative and not a substitute for a full DLP solution, but it
catches the common high-risk identifiers.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List

# Order matters: more specific patterns first so they win the match.
_PATTERNS: Dict[str, re.Pattern] = {
    "email": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    "credit_card": re.compile(r"\b(?:\d[ -]*?){13,16}\b"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "phone": re.compile(
        r"\b(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?){2,4}\d{2,4}\b"
    ),
    "ip_address": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
}

_PLACEHOLDER = "[REDACTED_{}]"


@dataclass
class PIIResult:
    """The outcome of scanning a piece of text for PII."""

    redacted_text: str
    found: Dict[str, List[str]] = field(default_factory=dict)

    @property
    def has_pii(self) -> bool:
        return bool(self.found)


def scan(text: str) -> PIIResult:
    """Scan ``text`` for PII and return a :class:`PIIResult` with the text
    redacted and a record of what was found (by category)."""
    if not text:
        return PIIResult(redacted_text=text or "", found={})

    found: Dict[str, List[str]] = {}
    redacted = text
    for label, pattern in _PATTERNS.items():
        matches = pattern.findall(redacted)
        # findall may return tuples for grouped patterns; normalize to strings.
        flat = [m if isinstance(m, str) else "".join(m) for m in matches]
        flat = [m for m in flat if m.strip()]
        if not flat:
            continue
        found[label] = flat
        redacted = pattern.sub(_PLACEHOLDER.format(label.upper()), redacted)
    return PIIResult(redacted_text=redacted, found=found)


def redact(text: str) -> str:
    """Convenience wrapper returning only the redacted text."""
    return scan(text).redacted_text


def contains_pii(text: str) -> bool:
    """Return True if ``text`` appears to contain PII."""
    return scan(text).has_pii


def scrub(value):
    """Recursively redact PII inside strings within dicts/lists/tuples."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return type(value)(scrub(v) for v in value)
    return value
