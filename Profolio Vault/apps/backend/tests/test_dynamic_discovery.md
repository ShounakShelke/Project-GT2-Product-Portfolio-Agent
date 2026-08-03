# test_dynamic_discovery.py

**Path:** `apps\backend\tests\test_dynamic_discovery.py`

## Imports
- `pytest`
- `app.extractors.source_adapters`
- `app.services.source_cache`
- `tempfile`
- `os`
- `app.schemas.research`
- `app.schemas.enums`

## Classes

## Functions
- `cache_service`
- `test_source_cache_add_get`

## Source Code
```python
import pytest
from app.extractors.source_adapters import SourceAdapterRegistry
from app.services.source_cache import SourceCacheService
import tempfile
import os


@pytest.fixture
def cache_service():
    with tempfile.NamedTemporaryFile(delete=False) as f:
        temp_name = f.name

    service = SourceCacheService(cache_file=temp_name)
    yield service

    if os.path.exists(temp_name):
        os.remove(temp_name)


def test_source_cache_add_get(cache_service):
    cache_service.add_official_source("Tata Motors", "https://tatamotors.com")
    cache_service.add_source("Tata Motors", "https://dealer.tatamotors.com")

    cached = cache_service.get_sources("Tata Motors")
    assert cached is not None
    assert cached.official == "https://tatamotors.com"
    assert "https://dealer.tatamotors.com" in cached.sources


@pytest.mark.asyncio
async def test_source_adapter_registry_dynamic(cache_service, monkeypatch):
    registry = SourceAdapterRegistry()
    registry.cache_service = cache_service

    # Mock live research
    async def mock_search(query, manufacturer):
        from app.schemas.research import DiscoveredSource
        from app.schemas.enums import SourceType, SourceLevel

        return [
            DiscoveredSource(
                source_url="https://mockoem.com",
                source_type=SourceType.WEB,
                source_level=SourceLevel.PRIMARY,
                manufacturer=manufacturer,
                title="Mock OEM Official",
                seed_text="Welcome",
            )
        ]

    monkeypatch.setattr(registry.live_research, "search", mock_search)

    # Test discovery
    urls = await registry.get_or_discover_sources("Mock OEM")
    assert len(urls) == 1
    assert urls[0] == "https://mockoem.com"

    # Test cache reuse
    cached = cache_service.get_sources("Mock OEM")
    assert cached.official == "https://mockoem.com"

    # Test dynamic adapter generation
    adapter = registry.adapter_for("https://mockoem.com/trucks", "Mock OEM")
    assert adapter.tier == 1
    assert "Mock OEM" in adapter.name

```
