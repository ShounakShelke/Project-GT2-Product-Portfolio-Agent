# placeholder_number_extractor.py

**Path:** `apps\backend\app\services\placeholder_number_extractor.py`

## Imports
- `re`

## Classes

## Functions
- `is_probably_placeholder`
- `extract_numeric_km`

## Source Code
```python
import re


_FUZZY_PLACEHOLDER = {
    "n/a",
    "na",
    "not publicly available",
    "not available",
    "not provided",
    "specification available",
    "available on request",
    "diesel",
    "petrol",
    "ev",
    "electric",
    "battery electric",
    "bev",
    "commercial vehicle platform",
    "commercial vehicle",
}


def is_probably_placeholder(value: str | None) -> bool:
    if not value:
        return True
    v = str(value).strip().lower()
    if not v:
        return True
    if v in _FUZZY_PLACEHOLDER:
        return True
    # common patterns where numeric is missing
    if "km" not in v and not re.search(r"\d", v):
        # allow plain numeric km ranges to pass
        return True
    return False


def extract_numeric_km(value: str | None) -> str | None:
    if not value:
        return None
    s = str(value)
    # Prefer explicit km
    m = re.search(
        r"(\d[\d,]*(?:\.\d+)?)\s*(?:-\s*(\d[\d,]*(?:\.\d+)?))?\s*km\b", s, flags=re.IGNORECASE
    )
    if m:
        a = m.group(1).replace(",", "").strip()
        b = m.group(2).replace(",", "").strip() if m.group(2) else None
        return f"{a}-{b} km" if b else f"{a} km"

    # If no km but we find numbers (single or pair), return km inferred
    nums = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    if not nums:
        return None
    nums = [n.replace(",", "") for n in nums]
    if len(nums) >= 2:
        return f"{nums[0]}-{nums[1]} km"
    return f"{nums[0]} km"

```
