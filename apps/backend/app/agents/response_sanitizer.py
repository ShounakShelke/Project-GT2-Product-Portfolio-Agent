"""
Response Sanitizer — strips raw retrieval artifacts before they reach the LLM formatter.

Applied immediately after retrieval, before any LLM prompt is constructed.
"""
import re


# Patterns that must NEVER reach the user
_LABEL_PATTERNS = [
    re.compile(r"^\s*[a-z_]{1,20}:\s*$", re.MULTILINE),        # "label:" alone on a line
    re.compile(r"^\s*a:\s*", re.MULTILINE),                      # "a: " prefix
    re.compile(r"^\s*•\s*$", re.MULTILINE),                      # isolated bullet character
    re.compile(r"N/A \(not verified\)", re.IGNORECASE),          # raw missing-data token
    re.compile(r"\bN/A\b", re.IGNORECASE),                       # standalone N/A
    re.compile(r"^\s*label:\s*", re.MULTILINE | re.IGNORECASE),  # "label:" prefix
]

_EMPTY_FIELD_PATTERN = re.compile(
    r"\|\s*[^|]+\s*\|\s*(?:N/A[^|]*)?\s*\|", re.IGNORECASE
)


def sanitize_text(text: str) -> str:
    """Remove all raw retrieval artifacts from a free-text string."""
    if not text:
        return text

    for pattern in _LABEL_PATTERNS:
        text = pattern.sub("", text)

    # Collapse 3+ consecutive blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def sanitize_score(value: float | int | None, field_name: str = "score") -> float:
    """
    Enforce that score values are always 0–100.
    Logs and corrects impossible values like 8400%.
    """
    if value is None:
        return 0.0
    if value > 100:
        import logging
        logging.getLogger(__name__).warning(
            "Score field '%s' has impossible value %s — clamping to 100.", field_name, value
        )
        return 100.0
    if value < 0:
        return 0.0
    return float(value)


def sanitize_table_rows(rows: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """
    Remove table rows where value is empty, N/A, or unavailable.
    """
    keep = []
    for label, value in rows:
        if not value:
            continue
        clean_val = value.strip()
        if re.match(r"^(N/A|n/a|unavailable|none|null|-)$", clean_val, re.IGNORECASE):
            continue
        keep.append((label, clean_val))
    return keep


def sanitize_sources(sources: list) -> str:
    """
    Format sources into a clean Markdown list.
    Never: '✓ Official\n✓ Official\n✓ Official'
    Always: '- Source Title'
    """
    if not sources:
        return ""

    seen = set()
    lines = ["## Sources", ""]
    for source in sources:
        title = getattr(source, "title", None) or getattr(source, "url", None) or "Source"
        if title in seen:
            continue
        seen.add(title)
        lines.append(f"- {title}")

    return "\n".join(lines)
