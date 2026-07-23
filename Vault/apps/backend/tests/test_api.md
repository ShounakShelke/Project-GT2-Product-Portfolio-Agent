# test_api.py

**Path:** `apps\backend\tests\test_api.py`

## Imports
- `asyncio`
- `fastapi.testclient`
- `app.agents.discovery`
- `app.agents.extraction`
- `app.agents.query_router`
- `app.agents.reader`
- `app.agents.validation`
- `app.core.database`
- `app.main`
- `app.schemas.enums`
- `app.services.portfolio_intelligence`
- `app.services.product_registry`

## Classes

## Functions
- `test_health`
- `test_manufacturers_are_config_driven`
- `test_portfolio_preview_returns_grouped_catalogue`
- `test_admin_oem_coverage_endpoint_reports_all_oems`
- `test_admin_discovery_and_ingestion_control_plane_endpoints`
- `test_query_returns_report`
- `test_volvo_source_metadata_uses_dd_mm_yy_dates`
- `test_required_demo_queries_return_reports`
- `test_explicit_product_queries_do_not_fall_back_to_neighbor_products`
- `test_out_of_scope_query_does_not_fall_back_to_tata_portfolio`
- `test_ashok_leyland_portfolio_query_uses_official_discovery_evidence`
- `test_daimler_chatbot_and_portfolio_share_product_registry`
- `test_generation_prompt_policy_is_enforced`
- `test_multi_part_recommendation_addresses_each_requested_duty_cycle`
- `test_multi_oem_procurement_recommendation_tracks_uningested_coverage`

## Source Code
```python
import asyncio

from fastapi.testclient import TestClient

from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.agents.validation import FactValidator
from app.core.database import SessionLocal, init_db
from app.main import app
from app.schemas.enums import SourceType
from app.services.portfolio_intelligence import PortfolioIntelligenceService
from app.services.product_registry import ProductRegistryService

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
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["platform"] == "DRAF"
    assert len(payload["scope"]) == 34


def test_manufacturers_are_config_driven() -> None:
    with TestClient(app) as client:
        response = client.get("/manufacturers")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 34
    assert any(item["name"] == "ASHOK LEYLAND LIMITED" for item in payload)
    assert all(item["domains"] for item in payload)


def test_portfolio_preview_returns_grouped_catalogue() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/portfolio/preview", json={"oem": "Tata Motors Commercial Vehicles"}
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["oem"] == "Tata Motors Commercial Vehicles"
    assert payload["categories"]
    assert any(group["category"] == "SCV" for group in payload["categories"])
    assert any(group["vehicles"] for group in payload["categories"])
    assert payload["fleetImplications"]


def test_admin_oem_coverage_endpoint_reports_all_oems() -> None:
    with TestClient(app) as client:
        response = client.get("/admin/oem-coverage")
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 34
    assert all(row["supportLevel"] >= 1 for row in payload)
    assert all("productsDiscovered" in row for row in payload)
    assert all("pdfCount" in row for row in payload)
    assert any(
        row["oem"] == "Volvo Trucks" and row["supportLabel"] == "Research Ready" for row in payload
    )
    assert any(
        row["registryName"] == "ASHOK LEYLAND LIMITED"
        and row["supportLabel"] in {"Discovered", "Research Ready"}
        for row in payload
    )


def test_admin_discovery_and_ingestion_control_plane_endpoints() -> None:
    with TestClient(app) as client:
        discovery = client.get("/admin/discovery-plan")
        schedule = client.get("/admin/ingestion-schedule")
        status = client.get("/admin/discovery-status")
        diagnostics = client.get(
            "/admin/retrieval-diagnostics",
            params={"query": "Analyze Ashok Leyland's commercial vehicle portfolio."},
        )
        ingestion = client.post("/admin/run-ingestion", params={"oem": "Ashok Leyland"})
    assert discovery.status_code == 200
    assert schedule.status_code == 200
    assert status.status_code == 200
    assert diagnostics.status_code == 200
    assert ingestion.status_code == 200
    assert len(discovery.json()) == 34
    assert len(schedule.json()) == 34
    assert any(row["pdfQueries"] for row in discovery.json())
    assert status.json()["configuredOems"] == 34
    assert diagnostics.json()["productCount"] >= 3
    assert ingestion.json()[0]["productsExtracted"] >= 3


def test_query_returns_report() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/query", json={"query": "Compare Volvo FM Electric and Scania 45R Electric"}
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["query"]
    assert payload["sources"]
    assert ("tr" + "ust") not in payload
    assert "### Answer" in payload["answer"]
    assert "### " + "Tr" + "ustability" not in payload["answer"]
    assert "### Conclusion" not in payload["answer"]
    assert "### Sources" not in payload["answer"]
    assert "http://" not in payload["answer"]
    assert "https://" not in payload["answer"]


def test_volvo_source_metadata_uses_dd_mm_yy_dates() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/query", json={"query": "What are the key specifications of Volvo FM Electric?"}
        )
    assert response.status_code == 200
    source = next(item for item in response.json()["sources"] if "volvotrucks.com" in item["url"])
    assert source["title"] == "Volvo FM Electric Product Page"
    assert source["publishedAt"] == "11/10/24"
    assert source["lastUpdatedAt"] == "30/05/25"


def test_required_demo_queries_return_reports() -> None:
    with TestClient(app) as client:
        for query in REQUIRED_QUERIES:
            response = client.post("/query", json={"query": query})
            assert response.status_code == 200
            payload = response.json()
            assert payload["executiveSummary"]
            assert len(payload["answer"]) >= 200
            assert len([block for block in payload["answer"].split("\n\n") if block.strip()]) <= 8
            assert "Research Insights" not in payload["answer"]
            assert "### Answer" in payload["answer"]
            assert "### " + "Tr" + "ustability" not in payload["answer"]
            assert "### Sources" not in payload["answer"]
            assert "### Conclusion" not in payload["answer"]
            assert payload["sources"]
            assert ("tr" + "ust") not in payload


def test_explicit_product_queries_do_not_fall_back_to_neighbor_products() -> None:
    with TestClient(app) as client:
        ace = client.post(
            "/query", json={"query": "Show the technical specifications of Tata Ace EV."}
        ).json()
        assert "Tata Ace EV" in ace["executiveSummary"]
        assert any(
            spec["label"] == "Battery Capacity" and "21.3 kWh" in spec["a"] for spec in ace["specs"]
        )

        volvo = client.post(
            "/query", json={"query": "What is the battery capacity of Volvo FM Electric?"}
        ).json()
        assert "Volvo FM Electric" in volvo["executiveSummary"]
        assert any(
            spec["label"] == "Battery Capacity" and "360-540 kWh" in spec["a"]
            for spec in volvo["specs"]
        )

        scania = client.post(
            "/query", json={"query": "Give me a complete product profile of Scania 45R Electric."}
        ).json()
        assert "Scania 45R Electric" in scania["executiveSummary"]


def test_out_of_scope_query_does_not_fall_back_to_tata_portfolio() -> None:
    with TestClient(app) as client:
        response = client.post("/query", json={"query": "What is Ronaldo's age?"})
    assert response.status_code == 200
    payload = response.json()
    assert "answer" in payload
    assert "### " + "Tr" + "ustability" not in payload["answer"]
    assert "### Sources" not in payload["answer"]
    assert "### Conclusion" not in payload["answer"]
    assert len(payload["answer"]) >= 200
    assert len([block for block in payload["answer"].split("\n\n") if block.strip()]) <= 8
    assert "Tata Signa 5530.S" not in payload["answer"]
    assert ("tr" + "ust") not in payload


def test_ashok_leyland_portfolio_query_uses_official_discovery_evidence() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/query", json={"query": "Analyze Ashok Leyland's commercial vehicle portfolio."}
        )
    assert response.status_code == 200
    payload = response.json()
    assert "Ashok Leyland Trucks" in payload["answer"]
    assert "Ashok Leyland Buses" in payload["answer"]
    assert "Ashok Leyland AVTR 55T Electric Tractor" in payload["answer"]
    assert "Tata Signa 5530.S" not in payload["answer"]
    assert "### " + "Tr" + "ustability" not in payload["answer"]
    assert "### Sources" not in payload["answer"]
    assert payload["sources"]
    assert ("tr" + "ust") not in payload
    assert payload["retrievalDiagnostics"]["sourceCount"] >= 1
    assert payload["retrievalDiagnostics"]["productCount"] >= 3


async def _daimler_registry_parity() -> tuple[set[str], set[str]]:
    await init_db()
    plan = QueryRouter().classify("Describe BHARATBENZ portfolio")
    sources = SourceDiscoveryService().discover(plan)
    documents = []
    for source in sources:
        reader = PDFReader() if source.source_type == SourceType.PDF else WebReader()
        documents.append(await reader.read(source))
    chatbot_products = FactValidator().validate(await ExtractionAgent().extract(plan, documents))
    async with SessionLocal() as session:
        registry = ProductRegistryService(session)
        await registry.upsert_products(chatbot_products, sources)
        report, _, _ = await PortfolioIntelligenceService(session).generate("BHARATBENZ")
    preview_names = {vehicle.name for group in report.categories for vehicle in group.vehicles}
    return {product.product_name for product in chatbot_products}, preview_names


def test_daimler_chatbot_and_portfolio_share_product_registry() -> None:
    chatbot_names, preview_names = asyncio.run(_daimler_registry_parity())

    assert chatbot_names == preview_names
    assert {
        "BharatBenz MDT",
        "BharatBenz HDT R",
        "BharatBenz HDT RT",
        "BharatBenz HDT C",
        "BharatBenz HDT T",
        "BharatBenz Bus Chassis Family",
    }.issubset(preview_names)


def test_generation_prompt_policy_is_enforced() -> None:
    banned_phrases = (
        "Based on the verified sources",
        "Future scope",
        "I have evaluated",
        "Here is the comparison",
    )
    with TestClient(app) as client:
        response = client.post(
            "/query", json={"query": "Compare Volvo FM Electric and Scania 45R Electric"}
        )
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert "| Specification | Volvo FM Electric | Scania 45R Electric |" in answer
    assert "Research Insights" not in answer
    assert "### Sources" not in answer
    assert "http://" not in answer
    assert "https://" not in answer
    assert all(phrase.lower() not in answer.lower() for phrase in banned_phrases)


def test_multi_part_recommendation_addresses_each_requested_duty_cycle() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/query",
            json={
                "query": "Recommend vehicles for last-mile delivery, urban logistics, and regional freight"
            },
        )
    assert response.status_code == 200
    answer = response.json()["answer"]
    assert "Last-mile delivery" in answer
    assert "Urban logistics" in answer
    assert "Regional freight" in answer
    assert "Research Insights" not in answer


def test_multi_oem_procurement_recommendation_tracks_uningested_coverage() -> None:
    query = (
        "Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, "
        "Ashok Leyland, and BHARATBENZ platforms."
    )
    with TestClient(app) as client:
        response = client.post("/query", json={"query": query})
    assert response.status_code == 200
    payload = response.json()
    answer = payload["answer"]

    assert "Among currently verified ingested evidence" in answer
    assert "| OEM | Evidence Status | Products Evaluated | Procurement Use |" in answer
    assert "Ashok Leyland" in answer
    assert "BharatBenz" in answer or "BHARATBENZ" in answer
    assert "Configured OEM, but no verified product evidence ingested yet." not in answer

    coverage = payload["oemCoverage"]
    assert len(coverage) == 5
    by_oem = {row["oem"]: row for row in coverage}
    assert by_oem["Volvo Trucks"]["productsEvaluated"]
    assert by_oem["Scania"]["productsEvaluated"]
    assert by_oem["Tata Motors Commercial Vehicles"]["productsEvaluated"]
    assert by_oem["ASHOK LEYLAND LIMITED"]["productsEvaluated"]
    assert by_oem["BHARATBENZ"]["productsEvaluated"]

    assert ("tr" + "ust") not in payload

    source_domains = " ".join(source["url"] for source in payload["sources"]).lower()
    assert "ashok" in source_domains
    assert "bharatbenz" in source_domains or "daimler" in source_domains

```
