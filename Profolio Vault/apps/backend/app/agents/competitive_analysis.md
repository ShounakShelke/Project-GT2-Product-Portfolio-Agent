# competitive_analysis.py

**Path:** `apps\backend\app\agents\competitive_analysis.py`

## Imports
- `__future__`
- `app.schemas.research`

## Classes
- `CompetitiveAnalysisAgent`

## Functions
- `analyze`
- `_resolve_competitors`
- `_same_segment`
- `_market_position`
- `_advantages`
- `_disadvantages`
- `_collect_sources`
- `_completeness_score`
- `_add`

## Source Code
```python
"""
competitive_analysis.py
-----------------------
Production-grade CompetitiveAnalysisAgent for the DRAF platform.

Responsibilities
----------------
- Identify relevant market competitors via a curated KNOWN_COMPETITORS lookup,
  with a same-segment fallback for products not in the curated map.
- Derive a concise marketPosition string from the product's category / vehicle-type
  profile using a structured MARKET_POSITIONS dictionary.
- Surface up to 4 advantages from high-confidence, non-REJECT attributes
  (evidence_weight >= 80).
- Surface up to 4 disadvantages from REJECT attributes and missing critical
  procurement fields (Payload, GVW, Price, Primary Application).
- Collect up to 5 deduplicated source URLs (product source + attribute sources).
- Return benchmarks sorted by data completeness (most complete first).
"""

from __future__ import annotations

from app.schemas.research import CompetitiveBenchmark, ExtractedProduct

# ---------------------------------------------------------------------------
# Curated competitor relationships keyed on lower-case product-name fragments.
# Values are ordered lists of direct competitor model names.
# ---------------------------------------------------------------------------
KNOWN_COMPETITORS: dict[str, list[str]] = {
    "tata signa": ["BharatBenz 5532T", "Ashok Leyland 5532", "Eicher Pro 6055"],
    "tata prima": ["Volvo FMX", "Scania R-Series", "BharatBenz 4928T"],
    "tata ace": ["Mahindra Jeeto", "Mahindra Supro", "Piaggio Ape"],
    "volvo fm": ["Scania R-Series", "Mercedes Actros", "MAN TGX"],
    "scania r": ["Volvo FH", "Mercedes Actros", "DAF XF"],
    "bharatbenz hdt t": ["Tata Prima", "Ashok Leyland Captain", "Eicher Pro"],
    "eicher pro": ["Tata Signa", "BharatBenz MDT", "Ashok Leyland Boss"],
    "ashok leyland boss": ["Eicher Pro 3015", "Tata LPT 1412", "BharatBenz 1215R"],
}

# ---------------------------------------------------------------------------
# Market position descriptors keyed on segment tokens that appear in the
# combined category / vehicle_type / use_cases profile string.
# Keys are evaluated in order; first match wins.
# ---------------------------------------------------------------------------
MARKET_POSITIONS: dict[str, str] = {
    "electric": (
        "Emerging electric commercial vehicle with zero-emission positioning "
        "for urban and regulated corridors"
    ),
    "tractor": ("Heavy-duty tractor unit for long-haul and tractor-trailer operations"),
    "tipper": ("Construction and mining tipper for bulk material haulage"),
    "bus": ("Passenger mobility platform for institutional, city, or intercity routes"),
    "hcv": ("Heavy commercial vehicle platform for high-GVW freight operations"),
    "mcv": ("Medium commercial vehicle for regional and hub-and-spoke distribution"),
    "lcv": ("Light commercial vehicle for last-mile and urban delivery operations"),
    "scv": ("Small commercial vehicle for city last-mile and micro-distribution"),
}

# Fields whose absence constitutes a procurement disadvantage.
_CRITICAL_PROCUREMENT_FIELDS: tuple[str, ...] = (
    "Payload",
    "GVW",
    "Price",
    "Primary Application",
)

# Attributes to mine for advantages (checked in priority order).
_ADVANTAGE_PRIORITY_LABELS: tuple[str, ...] = (
    "Primary Application",
    "Payload",
    "GVW",
    "GVW/GTW",
    "Powertrain",
    "Range",
    "Charging",
    "Service Network",
    "Engine",
    "Transmission",
)

# Minimum evidence weight required for a fact to be surfaced as an advantage.
_MIN_ADVANTAGE_EVIDENCE_WEIGHT: int = 80


class CompetitiveAnalysisAgent:
    """Produce CompetitiveBenchmark records for every product in a research run."""

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze(self, products: list[ExtractedProduct]) -> list[CompetitiveBenchmark]:
        """
        Analyse a list of ExtractedProduct objects and return one
        CompetitiveBenchmark per product, sorted so the most data-complete
        products appear first.

        Parameters
        ----------
        products:
            All products resolved during the current research run.

        Returns
        -------
        list[CompetitiveBenchmark]
            Benchmarks sorted by descending data-completeness score.
        """
        benchmarks: list[CompetitiveBenchmark] = []

        for product in products:
            competitors = self._resolve_competitors(product, products)
            benchmark = CompetitiveBenchmark(
                product=product.product_name,
                competitors=competitors,
                marketPosition=self._market_position(product),
                advantages=self._advantages(product),
                disadvantages=self._disadvantages(product),
                sources=self._collect_sources(product),
            )
            benchmarks.append(benchmark)

        # Sort: most data-complete benchmarks first.
        benchmarks.sort(key=self._completeness_score, reverse=True)
        return benchmarks

    # ------------------------------------------------------------------
    # Competitor resolution
    # ------------------------------------------------------------------

    def _resolve_competitors(
        self,
        product: ExtractedProduct,
        all_products: list[ExtractedProduct],
    ) -> list[str]:
        """
        Return up to 3 competitor names for *product*.

        Strategy
        --------
        1. Iterate KNOWN_COMPETITORS; if any map key is a substring of the
           lower-cased product name, use that entry's competitor list.
        2. Fall back to same-segment matching from *all_products*.
        """
        name_lower = product.product_name.lower()

        # --- Curated lookup ---
        for fragment, known in KNOWN_COMPETITORS.items():
            if fragment in name_lower:
                return list(known)[:3]

        # --- Same-segment fallback ---
        fallback: list[str] = [
            candidate.product_name
            for candidate in all_products
            if candidate.product_name != product.product_name
            and self._same_segment(product, candidate)
        ]
        return fallback[:3]

    def _same_segment(
        self,
        left: ExtractedProduct,
        right: ExtractedProduct,
    ) -> bool:
        """Return True when two products share category OR vehicle_type."""
        return (
            left.category.lower() == right.category.lower()
            or left.vehicle_type.lower() == right.vehicle_type.lower()
        )

    # ------------------------------------------------------------------
    # Market position
    # ------------------------------------------------------------------

    def _market_position(self, product: ExtractedProduct) -> str:
        """
        Derive a market-position string by matching segment tokens against
        MARKET_POSITIONS.  Evaluates the combined profile of category,
        vehicle_type, and use_cases.
        """
        profile = " ".join([product.category, product.vehicle_type, *product.use_cases]).lower()

        # Also inspect a few key attributes that may carry segment signals.
        for attr_label in ("Primary Application", "Powertrain"):
            fact = product.attributes.get(attr_label)
            if fact and fact.value and fact.value != "REJECT":
                profile += f" {fact.value.lower()}"

        for token, description in MARKET_POSITIONS.items():
            if token in profile:
                return description

        return "General commercial vehicle platform for freight and mobility operations"

    # ------------------------------------------------------------------
    # Advantages
    # ------------------------------------------------------------------

    def _advantages(self, product: ExtractedProduct) -> list[str]:
        """
        Surface up to 4 advantages from facts with evidence_weight >= 80
        that are not marked REJECT.

        Returns a fallback string when no qualifying facts exist.
        """
        points: list[str] = []

        for label in _ADVANTAGE_PRIORITY_LABELS:
            if len(points) >= 4:
                break
            fact = product.attributes.get(label)
            if (
                fact is not None
                and fact.value
                and fact.value != "REJECT"
                and fact.evidence_weight >= _MIN_ADVANTAGE_EVIDENCE_WEIGHT
            ):
                points.append(f"{label}: {fact.value}")

        # Also scan remaining attributes not in the priority list.
        if len(points) < 4:
            for label, fact in product.attributes.items():
                if len(points) >= 4:
                    break
                if label in _ADVANTAGE_PRIORITY_LABELS:
                    continue
                if (
                    fact.value
                    and fact.value != "REJECT"
                    and fact.evidence_weight >= _MIN_ADVANTAGE_EVIDENCE_WEIGHT
                ):
                    points.append(f"{label}: {fact.value}")

        return points or ["Documented commercial vehicle profile with verified source evidence"]

    # ------------------------------------------------------------------
    # Disadvantages
    # ------------------------------------------------------------------

    def _disadvantages(self, product: ExtractedProduct) -> list[str]:
        """
        Surface up to 4 disadvantages from:
        1. Attributes explicitly marked REJECT.
        2. Missing critical procurement fields (Payload, GVW, Price,
           Primary Application) not present in the attribute map at all.
        """
        points: list[str] = []

        # Rejected attributes signal unreliable or unconfirmed data.
        for label, fact in product.attributes.items():
            if len(points) >= 4:
                break
            if fact.value == "REJECT":
                points.append(f"{label} data could not be verified from available sources")

        # Missing critical fields are a procurement risk.
        for critical_field in _CRITICAL_PROCUREMENT_FIELDS:
            if len(points) >= 4:
                break
            # Check for absence OR REJECT value.
            fact = product.attributes.get(critical_field)
            if fact is None or fact.value == "REJECT":
                points.append(
                    f"{critical_field} not resolved — OEM confirmation required before shortlisting"
                )

        return points or [
            "Configuration-specific procurement validation still required before final shortlisting"
        ]

    # ------------------------------------------------------------------
    # Source collection
    # ------------------------------------------------------------------

    def _collect_sources(self, product: ExtractedProduct) -> list[str]:
        """
        Return up to 5 unique, non-empty source URLs drawn from:
        - The product's own source URL.
        - Individual attribute source URLs.
        """
        seen: set[str] = set()
        ordered: list[str] = []

        def _add(url: str | None) -> None:
            if url and url.strip() and url not in seen:
                seen.add(url)
                ordered.append(url.strip())

        _add(product.source_url)
        for fact in product.attributes.values():
            if len(ordered) >= 5:
                break
            _add(fact.source)

        return ordered

    # ------------------------------------------------------------------
    # Sorting helper
    # ------------------------------------------------------------------

    @staticmethod
    def _completeness_score(benchmark: CompetitiveBenchmark) -> int:
        """
        Heuristic completeness score used to sort benchmarks.

        Points awarded:
        - +10 per competitor listed (max 30).
        - +20 if marketPosition is non-generic.
        - +10 per advantage listed (max 40).
        - +5 per source URL listed (max 25).
        Total ceiling: 115 (relative ordering only).
        """
        score = 0
        score += min(len(benchmark.competitors) * 10, 30)
        if benchmark.marketPosition and "General commercial" not in benchmark.marketPosition:
            score += 20
        score += min(len(benchmark.advantages) * 10, 40)
        score += min(len(benchmark.sources) * 5, 25)
        return score

```
