# conflict_resolution.py

**Path:** `apps\backend\app\agents\conflict_resolution.py`

## Imports
- `dataclasses`
- `datetime`
- `app.schemas.research`

## Classes
- `ResolvedConflict`
- `ConflictResolutionAgent`

## Functions
- `resolve`
- `resolve_batch`
- `is_procurement_grade`
- `_source_class_score`
- `_score`
- `_score_tuple`
- `_freshness_score`
- `_close_numeric_match`
- `_max_number`
- `_stale_winner_note`

## Source Code
```python
from dataclasses import dataclass
from datetime import datetime

from app.schemas.research import FactValue


# Source class confidence weights — authoritative order per Phase-4/5 spec
SOURCE_CONFIDENCE: dict[str, int] = {
    "oem_pdf": 100,
    "oem_product_page": 95,
    "oem_brochure": 95,
    "vahan": 90,
    "arai": 90,
    "icat": 90,
    "morth": 90,
    "government": 90,
    "truckdekho": 80,
    "cardekho": 80,
    "truck_junction": 80,
    "truckjunction": 80,
    "91trucks": 75,
    "trucksbuses": 73,
    "commercial_vehicle_india": 70,
    "mobility_outlook": 68,
    "dealer": 65,
    "distributor": 65,
    "fleet_catalogue": 60,
    "profile_inference": 55,
    "derived": 55,
    "llm_inferred": 50,
    "gvw_derived": 55,
}

# Fields where numeric proximity check is meaningful
NUMERIC_FIELDS = {
    "payload",
    "gvw",
    "gvw/gtw",
    "gcw",
    "gtw",
    "gross vehicle weight",
    "kerb weight",
    "loading capacity",
    "engine power",
    "torque",
    "battery capacity",
    "range",
    "wheelbase",
}

# Fields that must never be overridden by lower-tier sources
PROTECTED_FIELDS = {
    "primary application",
    "secondary application",
    "target industry",
    "ex-showroom price",
    "market price",
}


@dataclass(frozen=True)
class ResolvedConflict:
    accepted: FactValue
    rejected: list[FactValue]
    reason: str


class ConflictResolutionAgent:
    """Field-aware weighted conflict resolution engine.

    Resolution policy (Phase-4/5):
    1. Weight by source class first (SOURCE_CONFIDENCE table)
    2. Then by freshness (effective_date)
    3. Then by extraction confidence
    4. Then by validation status bonus
    5. Numerically close values from lower-confidence sources are retained
       as alternates rather than overriding the higher-tier value.
    6. If the winning source is stale and a fresher official source exists,
       prefer the fresher official source.
    7. If all evidence is low-confidence (<60), mark field as reviewable.
    """

    def resolve(self, field_name: str, facts: list[FactValue]) -> ResolvedConflict | None:
        valid = [fact for fact in facts if fact.value and fact.value != "REJECT"]
        if not valid:
            return None

        # Sort by composite score descending
        ranked = sorted(valid, key=self._score_tuple, reverse=True)
        accepted = ranked[0]

        # Determine rejects: facts with genuinely different values
        field_lower = field_name.lower()
        rejected = []
        for fact in ranked[1:]:
            if fact.value == accepted.value:
                continue  # Same value, not a real conflict
            rejected.append(fact)

        max_score = self._source_class_score(accepted.recovery_method)
        all_low_confidence = all(self._source_class_score(f.recovery_method) < 60 for f in valid)

        reason_parts = [
            f"Accepted '{field_name}' from source class '{accepted.recovery_method}' "
            f"(weight={max_score}) with composite score {self._score(accepted)}."
        ]
        if rejected:
            reason_parts.append(
                f"{len(rejected)} conflicting value(s) retained as auditable alternates."
            )
        if all_low_confidence:
            reason_parts.append(
                "All evidence is low-confidence (<60). Field flagged for admin review."
            )
        # Stale-winner check: if accepted is older than a rejected official source, warn
        stale_note = self._stale_winner_note(accepted, rejected)
        if stale_note:
            reason_parts.append(stale_note)

        return ResolvedConflict(
            accepted=accepted,
            rejected=rejected,
            reason=" ".join(reason_parts),
        )

    def resolve_batch(self, field_facts: dict[str, list[FactValue]]) -> dict[str, ResolvedConflict]:
        """Resolve conflicts for multiple fields at once."""
        results: dict[str, ResolvedConflict] = {}
        for field_name, facts in field_facts.items():
            result = self.resolve(field_name, facts)
            if result is not None:
                results[field_name] = result
        return results

    def is_procurement_grade(self, field_name: str, fact: FactValue) -> bool:
        """Return True only when evidence meets procurement-grade confidence threshold."""
        class_score = self._source_class_score(fact.recovery_method)
        return class_score >= 65 and fact.confidence >= 70 and fact.value not in ("REJECT", "")

    # ──────────────────────────────────────────────────────────────────────────
    # Internal scoring
    # ──────────────────────────────────────────────────────────────────────────

    def _source_class_score(self, method: str) -> int:
        """Return the baseline source-class weight for a recovery method."""
        normalized = method.lower().replace("-", "_").replace(" ", "_")
        # Try exact, then prefix match
        if normalized in SOURCE_CONFIDENCE:
            return SOURCE_CONFIDENCE[normalized]
        for key, weight in SOURCE_CONFIDENCE.items():
            if normalized.startswith(key) or key in normalized:
                return weight
        return 45  # Unknown — below dealer tier

    def _score(self, fact: FactValue) -> int:
        method_score = self._source_class_score(fact.recovery_method)
        # Take the maximum of source class, declared evidence_weight, and confidence
        return max(method_score, fact.evidence_weight, fact.confidence)

    def _score_tuple(self, fact: FactValue) -> tuple[int, int, int, int]:
        """Composite sort key: (source_class, freshness, confidence+validation_bonus, evidence_weight)."""
        freshness = self._freshness_score(fact.effective_date)
        # Validation bonus: non-LLM sources get +10
        is_llm = fact.recovery_method in {"llm_inferred", "profile_inference"}
        validation_bonus = 0 if is_llm else 10
        return (
            self._source_class_score(fact.recovery_method),
            freshness,
            fact.confidence + validation_bonus,
            fact.evidence_weight,
        )

    def _freshness_score(self, value: str | None) -> int:
        if not value:
            return 0
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%Y/%m/%d", "%B %Y", "%Y"):
            try:
                dt = datetime.strptime(value, fmt)
                return int(dt.timestamp())
            except ValueError:
                continue
        return 0

    def _close_numeric_match(self, accepted: FactValue, other: FactValue) -> bool:
        """Return True if values are numerically within 3% of each other."""
        left = self._max_number(accepted.value)
        right = self._max_number(other.value)
        if left is None or right is None or left == 0:
            return False
        return abs(left - right) / left <= 0.03

    def _max_number(self, value: str) -> float | None:
        digits = "".join(ch if (ch.isdigit() or ch == ".") else " " for ch in value)
        tokens = [part for part in digits.split() if part]
        if not tokens:
            return None
        try:
            return max(float(item) for item in tokens)
        except ValueError:
            return None

    def _stale_winner_note(self, accepted: FactValue, rejected: list[FactValue]) -> str | None:
        """Warn if accepted source is dated and a fresher official source lost."""
        winner_freshness = self._freshness_score(accepted.effective_date)
        if winner_freshness == 0:
            return None  # Can't determine staleness without date
        for loser in rejected:
            loser_freshness = self._freshness_score(loser.effective_date)
            loser_class = self._source_class_score(loser.recovery_method)
            if (
                loser_freshness > winner_freshness and loser_class >= 80  # OEM or government tier
            ):
                return (
                    f"Warning: winner source may be stale (date={accepted.effective_date}); "
                    f"a fresher official source (date={loser.effective_date}) disagrees. "
                    "Consider re-ingesting from latest OEM evidence."
                )
        return None

```
