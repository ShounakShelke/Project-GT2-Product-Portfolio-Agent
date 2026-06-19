import re
from typing import Optional


def _extract_fuel_type(powertrain: str | None, fuel_type: str | None, product_text: str) -> str | None:
    text = f"{powertrain or ''} {fuel_type or ''} {product_text or ''}".lower()

    # EV first
    if any(tok in text for tok in ("battery electric", "battery-electric", "bev", "ev", "electric")):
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
    km_matches = re.findall(r"(\d[\d,]*(?:\.\d+)?(?:\s*-\s*\d[\d,]*(?:\.\d+)?)?)\s*km\b", s, flags=re.IGNORECASE)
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


def format_range_with_fuel(range_value: str, powertrain: str | None = None, fuel_type: str | None = None, product_text: str = "") -> str:
    """Formats Range as: "EV: 150-200 km" / "Diesel: 600 km" / "Petrol: X km".

    If fuel type can’t be inferred, returns the original range_value (best effort).
    """
    fuel = _extract_fuel_type(powertrain, fuel_type, product_text)
    numeric = _normalize_range_numeric(range_value) if range_value else None

    if fuel and numeric:
        return f"{fuel}: {numeric}"

    if fuel and not numeric:
        # fuel known but numeric not parsed; still prefix fuel for consistency
        return f"{fuel}: {range_value.strip()}"

    # No fuel type inference: return the original (or numeric if we could parse)
    if numeric:
        return numeric
    return range_value.strip() if range_value else "Not Publicly Available"

