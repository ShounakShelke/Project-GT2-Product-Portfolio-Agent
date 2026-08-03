# comparative_intelligence.py

**Path:** `apps\backend\app\services\comparative_intelligence.py`

## Imports
- `collections`
- `dataclasses`
- `typing`

## Classes
- `ComparativeRecommendation`
- `ComparativeIntelligenceEngine`

## Functions
- `market_share_benchmarking`
- `product_gap_analysis`
- `recommendation_engine`
- `competitor_dashboard`
- `_category`
- `_feature_set`

## Source Code
```python
from collections import Counter
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ComparativeRecommendation:
    priority: str
    gap: str
    recommendation: str
    evidence: str


class ComparativeIntelligenceEngine:
    def market_share_benchmarking(
        self, products: list[dict[str, Any]], competitors: list[dict[str, Any]] | None = None
    ) -> dict[str, Any]:
        own_categories = Counter(self._category(product) for product in products)
        competitor_categories = Counter(self._category(product) for product in (competitors or []))
        return {
            "category_share_proxy": dict(own_categories),
            "competitor_positioning": dict(competitor_categories),
            "share_trend_inputs_required": ["registrations", "sales by category", "time period"],
        }

    def product_gap_analysis(
        self, products: list[dict[str, Any]], competitors: list[dict[str, Any]] | None = None
    ) -> list[ComparativeRecommendation]:
        own_features = self._feature_set(products)
        competitor_features = self._feature_set(competitors or [])
        missing_features = sorted(competitor_features - own_features)[:8]
        own_categories = {self._category(product) for product in products}
        missing_categories = [
            category
            for category in ("Long Haul EV", "Cold Chain", "Municipal EV", "Intercity Coach")
            if category not in own_categories
        ]
        recommendations = []
        for feature in missing_features:
            recommendations.append(
                ComparativeRecommendation(
                    "medium",
                    f"Missing feature: {feature}",
                    "Validate customer demand and add to benchmark roadmap if it improves duty-cycle fit.",
                    "Competitor feature set contains this signal.",
                )
            )
        for category in missing_categories:
            recommendations.append(
                ComparativeRecommendation(
                    "high",
                    f"Missing segment/category: {category}",
                    "Run opportunity sizing and source-backed competitor scan before launch planning.",
                    "Portfolio category map has no matching product.",
                )
            )
        return recommendations

    def recommendation_engine(
        self, products: list[dict[str, Any]], competitors: list[dict[str, Any]] | None = None
    ) -> list[ComparativeRecommendation]:
        gaps = self.product_gap_analysis(products, competitors)
        if gaps:
            return gaps
        return [
            ComparativeRecommendation(
                "low",
                "No immediate structural gap detected",
                "Keep refreshing graph relationships and track market-share signals monthly.",
                "Current structured portfolio covers the supplied competitor baseline.",
            )
        ]

    def competitor_dashboard(
        self, products: list[dict[str, Any]], competitors: list[dict[str, Any]] | None = None
    ) -> dict[str, Any]:
        return {
            "portfolio_map": self.market_share_benchmarking(products, competitors),
            "technology_comparison": {
                "own": sorted(self._feature_set(products)),
                "competitors": sorted(self._feature_set(competitors or [])),
            },
            "market_movement_tracking": "Connect registration, launch, pricing, and source refresh feeds for trend monitoring.",
            "strategic_positioning": self.recommendation_engine(products, competitors),
        }

    def _category(self, product: dict[str, Any]) -> str:
        return str(product.get("category") or product.get("product", {}).get("category") or "OTHER")

    def _feature_set(self, products: list[dict[str, Any]]) -> set[str]:
        features: set[str] = set()
        for product in products:
            for key in ("fuel", "powertrain", "range", "payload", "gvw"):
                value = product.get(key) or product.get("product", {}).get(key)
                if value:
                    features.add(f"{key}:{value}".lower())
            for feature in product.get("features", []):
                if isinstance(feature, dict) and feature.get("name"):
                    features.add(str(feature["name"]).lower())
        return features

```
