from app.agents.query_router import QueryRouter
from app.schemas.enums import QueryType


def test_router_classifies_required_queries() -> None:
    router = QueryRouter()
    assert router.classify("Tell me everything about Tata Signa 5530.S").query_type == QueryType.PRODUCT_DETAIL
    assert router.classify("Compare Volvo FM Electric and Scania 45R Electric").query_type == QueryType.PRODUCT_COMPARISON
    assert router.classify("Show all electric trucks offered by Volvo").query_type == QueryType.PRODUCT_LIST
    assert router.classify("What are the key specifications of Volvo FM Electric?").query_type == QueryType.SPECIFICATION_QUERY
    assert router.classify("Show the technical specifications of Tata Ace EV.").products == ["Tata Ace EV"]
    assert router.classify("What is the battery capacity of Volvo FM Electric?").query_type == QueryType.SPECIFICATION_QUERY
    assert router.classify("Give me a complete product profile of Scania 45R Electric.").products == ["Scania 45R Electric"]
    assert "out_of_scope" in router.classify("describe tata nano").filters
