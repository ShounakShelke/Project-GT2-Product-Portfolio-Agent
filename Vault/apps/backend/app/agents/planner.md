# planner.py

**Path:** `apps\backend\app\agents\planner.py`

## Imports
- `__future__`
- `app.schemas.enums`
- `app.schemas.research`

## Classes
- `PlannerAgent`

## Functions
- `plan`
- `_ensure_intent_facets`
- `_set_required_sections`
- `_set_required_fields`
- `_set_decision_mode`
- `_build_execution_stages`

## Source Code
```python
"""
ResearchPlannerAgent – upgraded planner for the DRAF CV-intelligence platform.

Responsibilities
----------------
* Emit the canonical 16-stage execution pipeline.
* Inject optional specialist stages for portfolio / market_intelligence / OEM intents.
* Populate intent_facets when the query-type implies them.
* Set required_sections, required_fields, and decision_mode based on intent.
"""

from __future__ import annotations

from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan

# ---------------------------------------------------------------------------
# Canonical 16-stage execution pipeline
# ---------------------------------------------------------------------------
_BASE_STAGES: list[str] = [
    "Query Classification",  # 0
    "Research Planning",  # 1
    "Source Discovery",  # 2
    "Document Reading",  # 3
    "Fact Extraction",  # 4
    "Field Recovery",  # 5
    "Validation",  # 6
    "Conflict Resolution",  # 7
    "Registry Persistence",  # 8
    "Knowledge Graph Update",  # 9
    "Retrieval Assembly",  # 10
    "Competitive Analysis",  # 11  (specialist stages inserted before this)
    "Procurement Analysis",  # 12
    "Decision Synthesis",  # 13
    "Report Generation",  # 14
    "Final Answer Generation",  # 15
]

# Position at which optional specialist stages are inserted
_SPECIALIST_INSERT_POS: int = 11

# ---------------------------------------------------------------------------
# Intent → required_sections mapping
# ---------------------------------------------------------------------------
_COMPARISON_SECTIONS: list[str] = [
    "Technical Analysis",
    "Commercial Analysis",
    "Operational Analysis",
    "Competitive Benchmark",
    "Procurement Recommendation",
    "Risk Analysis",
    "Final Decision",
]

_OEM_SECTIONS: list[str] = [
    "Company Position",
    "Portfolio Overview",
    "Applications",
    "Product Families",
    "Market Strategy",
    "Upcoming Models",
    "Competitors",
]

_FLEET_PROCUREMENT_SECTIONS: list[str] = [
    "Recommended Vehicles",
    "Operational Fit",
    "Scalability",
    "TCO Considerations",
    "Risk Analysis",
]

_DEFAULT_SECTIONS: list[str] = ["Answer", "Research Insights", "Sources"]

# ---------------------------------------------------------------------------
# Required field sets
# ---------------------------------------------------------------------------
_BASE_FIELDS: list[str] = [
    "Payload",
    "GVW",
    "Price",
    "Primary Application",
    "Powertrain",
]

_COMPARISON_EXTRA_FIELDS: list[str] = [
    "Competitors",
    "Advantages",
    "Disadvantages",
]

_PROCUREMENT_FLEET_EXTRA_FIELDS: list[str] = [
    "Service Network",
    "Scalability",
    "Risk",
]

# ---------------------------------------------------------------------------
# Intent-facet derivation from QueryType
# ---------------------------------------------------------------------------
_QUERY_TYPE_FACET_MAP: dict[QueryType, list[str]] = {
    QueryType.PRODUCT_COMPARISON: ["comparison", "product"],
    QueryType.PRODUCT_DETAIL: ["product"],
    QueryType.PRODUCT_LIST: ["product", "fleet_planning"],
    QueryType.SPECIFICATION_QUERY: ["product"],
    QueryType.MANUFACTURER_QUERY: ["oem"],
    QueryType.RESEARCH_QUERY: ["market_intelligence"],
}


# ---------------------------------------------------------------------------
# PlannerAgent
# ---------------------------------------------------------------------------
class PlannerAgent:
    """
    Builds a fully-populated :class:`QueryPlan` from a minimal skeleton.

    The caller is expected to have set at minimum:
        * ``plan.query``
        * ``plan.query_type``
        * ``plan.intent_facets``  (may be empty – will be derived from query_type)

    Everything else is computed here.
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def plan(self, plan: QueryPlan) -> QueryPlan:
        """Enrich *plan* in-place and return it."""
        self._ensure_intent_facets(plan)
        self._set_required_sections(plan)
        self._set_required_fields(plan)
        self._set_decision_mode(plan)
        self._build_execution_stages(plan)
        return plan

    # ------------------------------------------------------------------
    # Step 1 – intent facets
    # ------------------------------------------------------------------

    def _ensure_intent_facets(self, plan: QueryPlan) -> None:
        """
        If intent_facets is empty, derive a sensible default from query_type.
        Existing facets are preserved and deduplicated.
        """
        if not plan.intent_facets:
            plan.intent_facets = list(_QUERY_TYPE_FACET_MAP.get(plan.query_type, ["product"]))
        else:
            # Deduplicate while preserving insertion order
            seen: set[str] = set()
            deduped: list[str] = []
            for facet in plan.intent_facets:
                if facet not in seen:
                    seen.add(facet)
                    deduped.append(facet)
            plan.intent_facets = deduped

        # Normalise all tokens to lowercase
        plan.intent_facets = [f.lower() for f in plan.intent_facets]

    # ------------------------------------------------------------------
    # Step 2 – required sections
    # ------------------------------------------------------------------

    def _set_required_sections(self, plan: QueryPlan) -> None:
        """Populate required_sections only when not already set by upstream."""
        if plan.required_sections:
            return

        facets = set(plan.intent_facets)

        if "comparison" in facets:
            plan.required_sections = list(_COMPARISON_SECTIONS)
        elif "oem" in facets:
            plan.required_sections = list(_OEM_SECTIONS)
        elif "fleet_planning" in facets or "procurement" in facets:
            plan.required_sections = list(_FLEET_PROCUREMENT_SECTIONS)
        else:
            plan.required_sections = list(_DEFAULT_SECTIONS)

    # ------------------------------------------------------------------
    # Step 3 – required fields
    # ------------------------------------------------------------------

    def _set_required_fields(self, plan: QueryPlan) -> None:
        """Build required_fields from the base set plus intent-specific extras."""
        if plan.required_fields:
            return

        fields: list[str] = list(_BASE_FIELDS)
        facets = set(plan.intent_facets)

        if "comparison" in facets:
            fields.extend(_COMPARISON_EXTRA_FIELDS)

        if "procurement" in facets or "fleet_planning" in facets:
            for field in _PROCUREMENT_FLEET_EXTRA_FIELDS:
                if field not in fields:
                    fields.append(field)

        plan.required_fields = fields

    # ------------------------------------------------------------------
    # Step 4 – decision mode
    # ------------------------------------------------------------------

    def _set_decision_mode(self, plan: QueryPlan) -> None:
        """
        Queries that involve procurement-style intent get decision_mode='procurement'.
        All others receive the safe default 'advisory'.
        """
        procurement_facets = {"comparison", "procurement", "fleet_planning"}
        if procurement_facets.intersection(set(plan.intent_facets)):
            plan.decision_mode = "procurement"
        else:
            plan.decision_mode = "advisory"

    # ------------------------------------------------------------------
    # Step 5 – execution stages
    # ------------------------------------------------------------------

    def _build_execution_stages(self, plan: QueryPlan) -> None:
        """
        Compose the execution pipeline from the canonical 16-stage base list,
        optionally inserting one specialist stage at position 11.

        Specialist stage insertion (first matching rule wins):
          portfolio          → 'Portfolio Intelligence'
          market_intelligence → 'Market Strategy Analysis'
          oem (no comparison) → 'OEM Positioning Analysis'
        """
        stages: list[str] = list(_BASE_STAGES)
        facets = set(plan.intent_facets)

        if "portfolio" in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "Portfolio Intelligence")
        elif "market_intelligence" in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "Market Strategy Analysis")
        elif "oem" in facets and "comparison" not in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "OEM Positioning Analysis")

        plan.workflow_steps = stages
        plan.execution_stages = [step.lower().replace(" ", "_") for step in stages]

```
