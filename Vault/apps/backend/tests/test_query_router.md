# test_query_router.py

**Path:** `apps\backend\tests\test_query_router.py`

## Imports
- `app.agents.query_router`
- `app.schemas.enums`

## Classes

## Functions
- `test_router_classifies_required_queries`
- `test_procurement_query_routes_before_manufacturer_fallback`
- `test_explicit_product_comparison_stays_product_comparison`
- `test_loose_commercial_vehicle_queries_keep_researching`

## Source Code
```python
from app.agents.query_router import QueryRouter
from app.schemas.enums import QueryType


def test_router_classifies_required_queries() -> None:
    router = QueryRouter()
    assert (
        router.classify("Tell me everything about Tata Signa 5530.S").query_type
        == QueryType.PRODUCT_DETAIL
    )
    assert (
        router.classify("Compare Volvo FM Electric and Scania 45R Electric").query_type
        == QueryType.PRODUCT_COMPARISON
    )
    assert (
        router.classify("Show all electric trucks offered by Volvo").query_type
        == QueryType.PRODUCT_LIST
    )
    assert (
        router.classify("What are the key specifications of Volvo FM Electric?").query_type
        == QueryType.SPECIFICATION_QUERY
    )
    assert router.classify("Show the technical specifications of Tata Ace EV.").products == [
        "Tata Ace EV"
    ]
    assert (
        router.classify("What is the battery capacity of Volvo FM Electric?").query_type
        == QueryType.SPECIFICATION_QUERY
    )
    assert router.classify(
        "Give me a complete product profile of Scania 45R Electric."
    ).products == ["Scania 45R Electric"]
    assert "out_of_scope" in router.classify("describe tata nano").filters


def test_procurement_query_routes_before_manufacturer_fallback() -> None:
    router = QueryRouter()
    plan = router.classify(
        "Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, Ashok Leyland, and BHARATBENZ commercial vehicle platforms."
    )
    assert plan.query_type == QueryType.RESEARCH_QUERY
    assert "procurement_recommendation" in plan.filters
    assert "fleet_planning" in plan.filters
    assert "procurement_analysis" in plan.filters
    assert plan.requestedOems == [
        "Volvo Trucks",
        "Scania",
        "Tata Motors Commercial Vehicles",
        "ASHOK LEYLAND LIMITED",
        "BHARATBENZ",
    ]


def test_explicit_product_comparison_stays_product_comparison() -> None:
    router = QueryRouter()
    plan = router.classify("Compare Volvo FM Electric and Scania 45R Electric")
    assert plan.query_type == QueryType.PRODUCT_COMPARISON
    assert plan.products == ["Volvo FM Electric", "Scania 45R Electric"]


def test_loose_commercial_vehicle_queries_keep_researching() -> None:
    router = QueryRouter()
    plan = router.classify("best tata truck")
    assert plan.query_type == QueryType.RESEARCH_QUERY
    assert "out_of_scope" not in plan.filters
    assert "procurement_recommendation" in plan.filters

```
