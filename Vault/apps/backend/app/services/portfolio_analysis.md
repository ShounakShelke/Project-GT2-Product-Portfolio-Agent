# portfolio_analysis.py

**Path:** `apps\backend\app\services\portfolio_analysis.py`

## Imports
- `collections`
- `dataclasses`
- `typing`

## Classes
- `PortfolioInsight`
- `ProductPortfolioAnalysisEngine`

## Functions
- `analyze`
- `product_analysis`
- `market_analysis`
- `strategic_analysis`
- `_category`
- `_fuel`
- `_segments`
- `_overlap_groups`

## Source Code
```python
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PortfolioInsight:
    theme: str
    finding: str
    action: str
    confidence: float


class ProductPortfolioAnalysisEngine:
    def analyze(self, products: list[dict[str, Any]]) -> dict[str, list[PortfolioInsight]]:
        return {
            "product_analysis": self.product_analysis(products),
            "market_analysis": self.market_analysis(products),
            "strategic_analysis": self.strategic_analysis(products),
        }

    def product_analysis(self, products: list[dict[str, Any]]) -> list[PortfolioInsight]:
        categories = Counter(self._category(product) for product in products)
        fuels = Counter(self._fuel(product) for product in products)
        overlaps = self._overlap_groups(products)
        insights = [
            PortfolioInsight(
                "Product hierarchy",
                f"Portfolio spans {len(categories)} categories with concentration in {categories.most_common(1)[0][0] if categories else 'unknown'}.",
                "Use category depth as the first portfolio governance lens and set minimum evidence thresholds per category.",
                0.82,
            ),
            PortfolioInsight(
                "Technology adoption",
                f"Dominant powertrain signal is {fuels.most_common(1)[0][0] if fuels else 'unknown'}.",
                "Prioritize electric/CNG migration analysis where diesel products overlap urban delivery use cases.",
                0.78,
            ),
            PortfolioInsight(
                "Product overlap",
                f"Detected {len(overlaps)} application clusters with more than one product.",
                "Review high-overlap clusters for cannibalization, trim duplication, or position variants by payload and duty cycle.",
                0.76,
            ),
        ]
        if overlaps:
            first = overlaps[0]
            insights.append(
                PortfolioInsight(
                    "Cannibalization",
                    f"Potential overlap cluster: {', '.join(first[:5])}.",
                    "Separate pricing, payload, and route-fit messaging for this cluster before launching adjacent variants.",
                    0.72,
                )
            )
        return insights

    def market_analysis(self, products: list[dict[str, Any]]) -> list[PortfolioInsight]:
        segments = Counter(segment for product in products for segment in self._segments(product))
        categories = Counter(self._category(product) for product in products)
        whitespace = [
            segment
            for segment in (
                "Cold chain",
                "Municipal",
                "Long haul EV",
                "Intercity passenger",
                "Construction EV",
            )
            if segment not in segments
        ]
        return [
            PortfolioInsight(
                "Segment penetration",
                f"Top served segment is {segments.most_common(1)[0][0] if segments else 'unknown'}.",
                "Allocate research and sales plays by segment density, not only vehicle category.",
                0.8,
            ),
            PortfolioInsight(
                "White-space",
                f"Unserved or weakly represented opportunities include {', '.join(whitespace[:4])}.",
                "Validate these spaces against demand, charging/refueling readiness, and competitor presence before roadmap commitment.",
                0.68,
            ),
            PortfolioInsight(
                "Concentration",
                f"Category concentration: {dict(categories.most_common(4))}.",
                "Use concentration risk to guide launch sequencing and avoid over-investing in already crowded classes.",
                0.77,
            ),
        ]

    def strategic_analysis(self, products: list[dict[str, Any]]) -> list[PortfolioInsight]:
        ev_count = sum(1 for product in products if self._fuel(product) == "Electric")
        total = len(products) or 1
        return [
            PortfolioInsight(
                "Growth",
                f"Electric share is approximately {ev_count / total:.0%} of the structured portfolio.",
                "Expand electric variants where payload and last-mile application evidence is already strong.",
                0.75,
            ),
            PortfolioInsight(
                "Optimization",
                "Products with missing price, payload, or GVW weaken recommendation quality.",
                "Make these fields mandatory for graph ingestion and route missing values to recovery jobs.",
                0.84,
            ),
            PortfolioInsight(
                "Revenue mapping",
                "Revenue opportunity is strongest where differentiated payload, range, and application fit converge.",
                "Rank launch bets by segment demand, graph source confidence, and competitor gap severity.",
                0.7,
            ),
        ]

    def _category(self, product: dict[str, Any]) -> str:
        return str(product.get("category") or product.get("product", {}).get("category") or "OTHER")

    def _fuel(self, product: dict[str, Any]) -> str:
        text = " ".join(
            str(product.get(key, "")) for key in ("range", "fuel", "powertrain", "name")
        )
        for fuel in ("Electric", "CNG", "Diesel", "Petrol", "Hydrogen"):
            if fuel.lower() in text.lower():
                return fuel
        return "Unspecified"

    def _segments(self, product: dict[str, Any]) -> list[str]:
        application = str(
            product.get("application")
            or product.get("product", {}).get("application")
            or "Commercial Vehicles"
        )
        return [
            part.strip().title()
            for part in application.replace("&", ",").split(",")
            if part.strip()
        ]

    def _overlap_groups(self, products: list[dict[str, Any]]) -> list[list[str]]:
        groups: dict[str, list[str]] = defaultdict(list)
        for product in products:
            name = str(product.get("name") or product.get("product", {}).get("name") or "")
            for segment in self._segments(product):
                groups[segment].append(name)
        return [names for names in groups.values() if len(names) > 1]

```
