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
            assert payload["sources"]
            assert payload["trust"]["score"] >= 60


def test_explicit_product_queries_do_not_fall_back_to_neighbor_products() -> None:
    with TestClient(app) as client:
        ace = client.post("/query", json={"query": "Show the technical specifications of Tata Ace EV."}).json()
        assert "Tata Ace EV" in ace["executiveSummary"]
        assert any(spec["label"] == "Battery Capacity" and "21.3 kWh" in spec["a"] for spec in ace["specs"])

        volvo = client.post("/query", json={"query": "What is the battery capacity of Volvo FM Electric?"}).json()
        assert "Volvo FM Electric" in volvo["executiveSummary"]
        assert any(spec["label"] == "Battery Capacity" and spec["a"] == "REJECT" for spec in volvo["specs"])

        scania = client.post("/query", json={"query": "Give me a complete product profile of Scania 45R Electric."}).json()
        assert "Scania 45R Electric" in scania["executiveSummary"]
        assert not scania["executiveSummary"].startswith("Scania Battery Electric Truck")
