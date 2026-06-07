from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.schemas.enums import SourceType
import asyncio


def test_discovery_returns_only_official_sources_for_volvo_scania_comparison() -> None:
    plan = QueryRouter().classify("Compare Volvo FM Electric and Scania 45R Electric")
    sources = SourceDiscoveryService().discover(plan)
    urls = [source.source_url for source in sources]
    assert any("volvotrucks.com" in url for url in urls)
    assert any("scania.com" in url for url in urls)
    assert all(SourceDiscoveryService().validate_url(url) for url in urls)


def test_discovery_coverage_marks_configured_uningested_oems_without_fake_sources() -> None:
    coverage, sources = asyncio.run(_coverage_for_procurement_query())
    assert len(coverage) == 5
    by_oem = {row.oem: row for row in coverage}
    assert by_oem["ASHOK LEYLAND LIMITED"].evidenceStatus == "Configured OEM, but no verified product evidence ingested yet."
    assert by_oem["DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"].productsEvaluated == []
    urls = " ".join(source.source_url.lower() for source in sources)
    assert "ashok" not in urls
    assert "daimler" not in urls


async def _coverage_for_procurement_query():
    plan = QueryRouter().classify(
        "Generate a procurement recommendation for a fleet operator choosing between Volvo, Scania, Tata, Ashok Leyland, and Daimler India commercial vehicle platforms."
    )
    discovery = SourceDiscoveryService()
    sources = discovery.discover(plan)
    documents = []
    for source in sources:
        reader = PDFReader() if source.source_type == SourceType.PDF else WebReader()
        documents.append(await reader.read(source))
    products = await ExtractionAgent().extract(plan, documents)
    return discovery.coverage(plan, products, sources), sources
