from app.agents.discovery import SourceDiscoveryService
from app.agents.query_router import QueryRouter


def test_discovery_returns_only_official_sources_for_volvo_scania_comparison() -> None:
    plan = QueryRouter().classify("Compare Volvo FM Electric and Scania 45R Electric")
    sources = SourceDiscoveryService().discover(plan)
    urls = [source.source_url for source in sources]
    assert any("volvotrucks.com" in url for url in urls)
    assert any("scania.com" in url for url in urls)
    assert all(SourceDiscoveryService().validate_url(url) for url in urls)
