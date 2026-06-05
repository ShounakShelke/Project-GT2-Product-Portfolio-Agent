from fastapi.testclient import TestClient

from app.main import app

REQUIRED_QUERIES = [
    "Tell me everything about Tata Signa 5530.S",
    "Compare Volvo FM Electric and Scania 45R Electric",
    "Show all electric trucks offered by Tata Motors",
    "Show all electric trucks offered by Volvo",
    "Show all products offered by Scania",
    "What are the key specifications of Volvo FM Electric?",
    "Compare Tata electric trucks with Volvo electric trucks",
    "Show the technical specifications of Tata Ace EV.",
    "What is the battery capacity of Volvo FM Electric?",
    "Give me a complete product profile of Scania 45R Electric.",
]


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_query_returns_report() -> None:
    with TestClient(app) as client:
        response = client.post("/query", json={"query": "Compare Volvo FM Electric and Scania 45R Electric"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["query"]
    assert payload["sources"]
    assert payload["trust"]["score"] >= 60


def test_required_demo_queries_return_reports() -> None:
    with TestClient(app) as client:
        for query in REQUIRED_QUERIES:
            response = client.post("/query", json={"query": query})
            assert response.status_code == 200
            payload = response.json()
            assert payload["executiveSummary"]
            assert len(payload["answer"]) >= 200
            assert len([block for block in payload["answer"].split("\n\n") if block.strip()]) <= 5
            assert "Research Insights" in payload["answer"]
            assert payload["sources"]
            assert payload["trust"]["score"] >= 60


def test_explicit_product_queries_do_not_fall_back_to_neighbor_products() -> None:
    with TestClient(app) as client:
        ace = client.post("/query", json={"query": "Show the technical specifications of Tata Ace EV."}).json()
        assert "Tata Ace EV" in ace["executiveSummary"]
        assert any(spec["label"] == "Battery Capacity" and "21.3 kWh" in spec["a"] for spec in ace["specs"])

        volvo = client.post("/query", json={"query": "What is the battery capacity of Volvo FM Electric?"}).json()
        assert "Volvo FM Electric" in volvo["executiveSummary"]
        assert any(spec["label"] == "Battery Capacity" and "360-540 kWh" in spec["a"] for spec in volvo["specs"])

        scania = client.post("/query", json={"query": "Give me a complete product profile of Scania 45R Electric."}).json()
        assert "Scania 45R Electric" in scania["executiveSummary"]
        assert not scania["executiveSummary"].startswith("Scania Battery Electric Truck")


def test_out_of_scope_query_does_not_fall_back_to_tata_portfolio() -> None:
    with TestClient(app) as client:
        response = client.post("/query", json={"query": "describe tata nano"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"].startswith("That information was not found in the verified sources reviewed.")
    assert len(payload["answer"]) >= 200
    assert len([block for block in payload["answer"].split("\n\n") if block.strip()]) <= 5
    assert "Tata Signa 5530.S" not in payload["answer"]
    assert payload["sources"] == []
    assert payload["trust"]["status"] == "NOT_TRUSTED"


def test_generation_prompt_policy_is_enforced() -> None:
    banned_phrases = (
        "Based on the verified sources",
        "Future scope",
        "I have evaluated",
        "Here is the comparison",
    )
    with TestClient(app) as client:
        response = client.post("/query", json={"query": "Compare Volvo FM Electric and Scania 45R Electric"})
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert "| Specification | Volvo FM Electric | Scania 45R Electric |" in answer
    assert "Research Insights" in answer
    assert all(phrase.lower() not in answer.lower() for phrase in banned_phrases)


def test_multi_part_recommendation_addresses_each_requested_duty_cycle() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/query",
            json={"query": "Recommend vehicles for last-mile delivery, urban logistics, and regional freight"},
        )
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert "Last-mile delivery" in answer
    assert "Urban logistics" in answer
    assert "Regional freight" in answer
    assert "Research Insights" in answer
