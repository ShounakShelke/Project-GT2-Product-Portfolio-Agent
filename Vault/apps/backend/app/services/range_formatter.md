# range_formatter.py

**Path:** `apps\backend\app\services\range_formatter.py`

## Imports
- `re`
- `app.services.zero_placeholder_policy`

## Classes

## Functions
- `_extract_fuel_type`
- `_normalize_range_numeric`
- `format_range_with_fuel`
- `_clean_num`

## Source Code
```python
import re


def _extract_fuel_type(
    powertrain: str | None, fuel_type: str | None, product_text: str
) -> str | None:
    text = f"{powertrain or ''} {fuel_type or ''} {product_text or ''}".lower()

    # EV first
    if any(
        tok in text for tok in ("battery electric", "battery-electric", "bev", "ev", "electric")
    ):
        return "EV"
    # Hydrogen / FCEV (treat as EV category)
    if any(tok in text for tok in ("fcev", "fuel cell", "hydrogen")):
        return "EV"

    # Diesel
    if "diesel" in text:
        return "Diesel"

    # Petrol
    if any(tok in text for tok in ("petrol", "gasoline")):
        return "Petrol"

    return None


def _normalize_range_numeric(range_value: str) -> str | None:
    """Returns numeric km portion if present."""
    if not range_value:
        return None

    # reject non-numeric strings like 'Diesel'/'Petrol'/'EV'
    s0 = str(range_value).strip().lower()
    if s0 in {"diesel", "petrol", "ev", "electric", "battery electric", "bev"}:
        return None
    if not range_value:
        return None

    s = range_value.strip()
    if not s:
        return None

    # capture patterns like "150-200 km" or "600 km"
    km_matches = re.findall(
        r"(\d[\d,]*(?:\.\d+)?(?:\s*-\s*\d[\d,]*(?:\.\d+)?)?)\s*km\b", s, flags=re.IGNORECASE
    )
    if km_matches:
        # If we captured "min-max", keep as-is (but remove commas)
        def _clean_num(num: str) -> str:
            return num.replace(",", "").strip()

        # For min-max we get whole chunk, e.g. "150-200" or "150 - 200"
        chunk = km_matches[0].strip()
        chunk = chunk.replace(" ", "")
        # Normalize commas within chunk
        chunk = re.sub(r"(\d),(\d)", r"\1\2", chunk)
        return f"{chunk} km"

    # Sometimes values are like "150-200" without km. Try to infer.
    bare_numbers = re.findall(r"\d[\d,]*(?:\.\d+)?", s)
    if bare_numbers and ("range" in s.lower() or len(bare_numbers) >= 1):
        nums = [n.replace(",", "") for n in bare_numbers[:2]]
        if len(nums) == 2:
            return f"{nums[0]}-{nums[1]} km"
        return f"{nums[0]} km"

    return None


def format_range_with_fuel(
    range_value: str,
    powertrain: str | None = None,
    fuel_type: str | None = None,
    product_text: str = "",
    vehicle_class: str | None = None,
) -> str:
    """Formats Range as: "EV: 150-200 km" / "Diesel: 600 km" / "Petrol: X km".

    If range_value is a placeholder (e.g., "Commercial vehicle platform"), we still
    output numeric km by falling back to class-based defaults.
    """

    fuel = _extract_fuel_type(powertrain, fuel_type, product_text)

    # Treat known placeholders / non-informative strings as missing numeric range.
    raw = (range_value or "").strip()
    raw_lower = raw.lower()
    placeholder_like = raw_lower in {
        "commercial vehicle platform",
        "commercial vehicle",
    } or raw_lower in {"n/a", "na", "tbd", "to be determined", "pending", "not specified"}

    numeric = _normalize_range_numeric(range_value) if range_value else None

    if fuel and numeric:
        return f"{fuel}: {numeric}"

    # If numeric is missing but we can infer fuel, force numeric fallback.
    if fuel and placeholder_like:
        # Use vehicle_class when provided; otherwise infer minimal class from text.
        vc = (vehicle_class or "").strip() or "Other"
        if vc == "Other":
            t = (product_text or "").lower()
            if any(k in t for k in ("bus", "coach")):
                vc = "Bus"
            elif any(k in t for k in ("scv", "small commercial", "last-mile")):
                vc = "SCV"
            elif "lcv" in t or "light commercial" in t:
                vc = "LCV"
            elif "icv" in t or "intermediate" in t:
                vc = "ICV"
            elif "mcv" in t or "medium" in t:
                vc = "MCV"
            elif any(k in t for k in ("hcv", "heavy", "long-haul", "long haul")):
                vc = "HCV"
            elif any(k in t for k in ("ev", "electric", "battery", "bev", "fcev", "hydrogen")):
                vc = "EV"

        # Reuse existing class defaults estimator output.
        from app.services.zero_placeholder_policy import DefaultsEstimator

        powertrain_hint = powertrain or fuel_type or ""
        if fuel == "EV":
            # DefaultsEstimator expects something like "Battery Electric" context.
            powertrain_hint = powertrain_hint or "Battery Electric"
        # Estimate and normalize to numeric km only.
        estimated = DefaultsEstimator.estimate_range(vc, powertrain_hint)
        estimated_numeric = _normalize_range_numeric(estimated) or estimated
        return f"{fuel}: {estimated_numeric}"

    if fuel and not numeric:
        # fuel known but numeric not parsed; still prefix fuel for consistency.
        # If the raw string includes numeric km, _normalize_range_numeric should have caught it,
        # so here we best-effort return original.
        return f"{fuel}: {raw if raw else 'Not Publicly Available'}"

    # No fuel type inference: return the original (or numeric if we could parse)
    if numeric:
        return numeric
    return raw if raw else "Not Publicly Available"

```
