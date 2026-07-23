# test_portfolio_intelligence.py

**Path:** `apps\backend\tests\test_portfolio_intelligence.py`

## Imports
- `asyncio`
- `uuid`
- `pytest`
- `PIL`
- `app.core.database`
- `app.schemas.enums`
- `app.agents.conflict_resolution`
- `app.agents.reader`
- `app.agents.report_agent`
- `app.agents.validation`
- `app.schemas.research`
- `app.services.image_intelligence`
- `app.services.portfolio_intelligence`
- `app.services.product_registry`

## Classes

## Functions
- `test_portfolio_category_grouping_and_trust_scores`
- `test_trust_score_for_commercial_and_llm_recovery`
- `test_google_cse_and_tavily_image_parsing`
- `test_image_validation_rejects_bad_geometry_and_urls`
- `test_gemini_vision_validation_is_bypassed_when_disabled`
- `test_pdf_reader_extracts_text_from_pdf_bytes`
- `test_portfolio_preview_report_contains_grouped_categories`
- `test_bharatbenz_family_rows_are_valid_portfolio_rows`
- `test_product_registry_persists_attributes_and_sources`
- `test_navigation_menu_pollution_is_rejected_before_storage`
- `test_conflict_resolution_prefers_highest_confidence_fact`
- `test_long_haul_recommendation_penalizes_last_mile_vehicles`
- `test_empty_registry_portfolio_bootstraps_then_reads_registry`
- `test_upcoming_models_rejects_generic_news_and_marketplace_text`
- `test_verified_upcoming_models_uses_groq_cleaned_candidates`
- `_product`
- `_fact`

## Source Code
```python
import asyncio
from uuid import uuid4

import pytest
from PIL import Image

from app.core.database import SessionLocal, init_db
from app.schemas.enums import SourceLevel, SourceType
from app.agents.conflict_resolution import ConflictResolutionAgent
from app.agents.reader import PDFReader
from app.agents.report_agent import ReportAgent
from app.agents.validation import FactValidator
from app.schemas.research import (
    DiscoveredSource,
    ExtractedProduct,
    FactValue,
    RawDocument,
    UpcomingModel,
)
from app.services.image_intelligence import ImageCandidate, ImageIntelligenceService
from app.services.portfolio_intelligence import PortfolioIntelligenceService
from app.services.product_registry import ProductRegistryService


def test_portfolio_category_grouping_and_trust_scores() -> None:
    service = PortfolioIntelligenceService()
    scv = _product(
        "Tata Ace EV",
        "Small commercial vehicle",
        "Battery electric last-mile truck",
        {"GVW/GTW": _fact("1,840 kg")},
    )
    hcv = _product(
        "Tata Signa 5530.S", "Tractor-trailer", "4x2 prime mover", {"GVW/GTW": _fact("55,000 kg")}
    )
    bus = _product("Starbus EV", "Electric bus", "Passenger bus", {"Passengers": _fact("35")})

    assert service.category_for(scv) == "SCV"
    assert service.category_for(hcv) == "HCV"
    assert service.category_for(bus) == "Bus"
    assert service.trust_score(scv).score == 96


def test_trust_score_for_commercial_and_llm_recovery() -> None:
    service = PortfolioIntelligenceService()
    commercial = _product(
        "Example Truck",
        "Truck",
        "Cargo truck",
        {
            "Price": _fact(
                "Rs. 10 Lakh", source="https://trucks.cardekho.com/example", tier=3, weight=62
            )
        },
    )
    inferred = _product(
        "Example EV",
        "Electric truck",
        "Battery electric truck",
        {"Payload": _fact("1,500 kg", tier=5, weight=70, confidence=86, method="llm_inferred")},
    )

    assert service.trust_score(commercial).score == 62
    assert service.trust_score(inferred).score <= 70


def test_google_cse_and_tavily_image_parsing() -> None:
    service = ImageIntelligenceService()
    assert service.parse_google_cse_images(
        {"items": [{"link": "https://example.com/truck.png"}]}
    ) == ["https://example.com/truck.png"]
    assert service.parse_tavily_images({"images": [{"url": "https://example.com/photo.jpg"}]}) == [
        "https://example.com/photo.jpg"
    ]
    assert (
        service.youtube_thumbnail("https://www.youtube.com/watch?v=abc123")
        == "https://img.youtube.com/vi/abc123/maxresdefault.jpg"
    )


def test_image_validation_rejects_bad_geometry_and_urls() -> None:
    service = ImageIntelligenceService()
    assert service.reject_image_url("https://example.com/company-logo.png")
    assert not service.valid_vehicle_image(Image.new("RGB", (80, 80), "white"))
    assert service.valid_vehicle_image(Image.new("RGB", (320, 200), "white"))


def test_gemini_vision_validation_is_bypassed_when_disabled() -> None:
    service = ImageIntelligenceService()
    product = _product("Tata Ace EV", "SCV", "Electric truck", {})
    result = asyncio.run(
        service.validate_with_gemini(
            product,
            Image.new("RGB", (320, 200), "white"),
            ImageCandidate("https://example.com/ace.png", 1, "Official", "test"),
        )
    )
    assert result is True


def test_pdf_reader_extracts_text_from_pdf_bytes() -> None:
    fitz = pytest.importorskip("fitz")
    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "Payload 600 kg and GVW 1840 kg")
    content = pdf.tobytes()

    text = PDFReader()._pdf_to_text(content)

    assert "Payload 600 kg" in text


async def _preview_for_tata() -> dict:
    report, _, _ = await PortfolioIntelligenceService().generate("Tata Motors Commercial Vehicles")
    return report.model_dump(mode="json")


def test_portfolio_preview_report_contains_grouped_categories() -> None:
    payload = asyncio.run(_preview_for_tata())
    categories = {row["category"] for row in payload["categories"]}
    assert "SCV" in categories
    assert "HCV" in categories
    assert payload["fleetImplications"]


def test_bharatbenz_family_rows_are_valid_portfolio_rows() -> None:
    service = PortfolioIntelligenceService()
    products = [
        _product("BharatBenz MDT", "Truck portfolio", "Medium duty trucks", {}),
        _product("BharatBenz HDT R", "Truck portfolio", "Heavy duty rigid trucks", {}),
        _product("BharatBenz HDT RT", "Truck portfolio", "Heavy duty rigid tipper trucks", {}),
        _product("BharatBenz HDT C", "Truck portfolio", "Heavy duty construction trucks", {}),
        _product("BharatBenz HDT T", "Truck portfolio", "Heavy duty tractors", {}),
        _product(
            "BharatBenz Bus Chassis Family",
            "Bus family",
            "School, staff and heavy duty bus chassis",
            {},
        ),
        _product("BharatBenz Bus Portfolio", "Bus portfolio", "Bus chassis family", {}),
    ]

    names = {product.product_name for product in service._vehicle_rows(products)}

    assert names == {product.product_name for product in products}


async def _registry_persistence_roundtrip() -> tuple[list[str], str]:
    await init_db()
    suffix = uuid4().hex[:8]
    oem = f"Registry Test OEM {suffix}"
    source_url = f"https://example.com/{suffix}/truck"
    product = ExtractedProduct(
        manufacturer=oem,
        product_name=f"Registry Test Truck {suffix}",
        category="Truck model",
        vehicle_type="Medium duty truck",
        attributes={
            "Payload": _fact("1,500 kg", source=source_url),
            "GVW/GTW": _fact("7,200 kg", source=source_url),
            "Powertrain": _fact("Diesel", source=source_url),
        },
        use_cases=["Regional logistics"],
        features=[],
        source_url=source_url,
    )
    source = DiscoveredSource(
        source_url=source_url,
        source_type=SourceType.WEB,
        source_level=SourceLevel.OFFICIAL,
        manufacturer=oem,
        title="Registry Test Source",
    )
    async with SessionLocal() as session:
        registry = ProductRegistryService(session)
        await registry.upsert_products([product], [source])
        rows = await registry.list_products_for_oem(oem)
    return [row.product_name for row in rows], rows[0].attributes["Payload"].value


def test_product_registry_persists_attributes_and_sources() -> None:
    names, payload = asyncio.run(_registry_persistence_roundtrip())

    assert len(names) == 1
    assert names[0].startswith("Registry Test Truck")
    assert payload == "1,500 kg"


def test_navigation_menu_pollution_is_rejected_before_storage() -> None:
    product = _product(
        "Ashok Leyland Trucks",
        "Truck portfolio",
        "Medium and heavy commercial trucks",
        {
            "GVW/GTW": _fact(
                "About Us Trucks ICV Trucks ICV Trucks View More Boss Partner Super ecomet Star ICV Tippers Haulage View More"
            )
        },
    )

    validated = FactValidator().validate([product])

    assert validated[0].attributes["GVW/GTW"].value == "REJECT"


def test_conflict_resolution_prefers_highest_confidence_fact() -> None:
    oem_fact = _fact("16.2T", weight=95, method="oem_brochure")
    commercial_fact = _fact(
        "15.8T", source="https://trucks.cardekho.com/example", tier=3, weight=80, method="cardekho"
    )

    resolved = ConflictResolutionAgent().resolve("Payload", [commercial_fact, oem_fact])

    assert resolved is not None
    assert resolved.accepted.value == "16.2T"
    assert [fact.value for fact in resolved.rejected] == ["15.8T"]


def test_long_haul_recommendation_penalizes_last_mile_vehicles() -> None:
    agent = ReportAgent()
    ace = _product(
        "Tata Ace EV",
        "Small commercial vehicle",
        "SCV last-mile truck",
        {"Use Cases": _fact("Last-mile delivery"), "Payload": _fact("600 kg")},
    )
    signa = _product(
        "Tata Signa 5530.S",
        "Heavy tractor",
        "Heavy-duty prime mover tractor",
        {"Use Cases": _fact("Long-haul logistics"), "GVW/GTW": _fact("55,000 kg GCW/GVW class")},
    )

    assert agent._recommendation_score(
        "Recommend a vehicle for long-haul logistics", signa
    ) > agent._recommendation_score(
        "Recommend a vehicle for long-haul logistics",
        ace,
    )


async def _empty_registry_bootstrap_roundtrip(monkeypatch) -> tuple[int, list[str]]:
    await init_db()
    suffix = uuid4().hex[:8]
    oem = f"Bootstrap Test OEM {suffix}"
    source_url = f"https://example.com/{suffix}/bootstrap"
    calls = {"count": 0}

    async def fake_bootstrap(self, requested_oem):
        calls["count"] += 1
        product = ExtractedProduct(
            manufacturer=requested_oem,
            product_name=f"Bootstrap Test Truck {suffix}",
            category="Truck model",
            vehicle_type="Medium duty truck",
            attributes={"Payload": _fact("2,000 kg", source=source_url)},
            use_cases=["Regional logistics"],
            features=[],
            source_url=source_url,
        )
        source = DiscoveredSource(
            source_url=source_url,
            source_type=SourceType.WEB,
            source_level=SourceLevel.OFFICIAL,
            manufacturer=requested_oem,
            title="Bootstrap Test Source",
        )
        return [product], [source], []

    monkeypatch.setattr(PortfolioIntelligenceService, "_bootstrap_products", fake_bootstrap)
    async with SessionLocal() as session:
        report, products, _ = await PortfolioIntelligenceService(session).generate(oem)
    names = [vehicle.name for group in report.categories for vehicle in group.vehicles]
    return calls["count"], names or [product.product_name for product in products]


def test_empty_registry_portfolio_bootstraps_then_reads_registry(monkeypatch) -> None:
    calls, names = asyncio.run(_empty_registry_bootstrap_roundtrip(monkeypatch))

    assert calls == 1
    assert len(names) == 1
    assert names[0].startswith("Bootstrap Test Truck")


def test_upcoming_models_rejects_generic_news_and_marketplace_text() -> None:
    service = PortfolioIntelligenceService()
    docs = [
        RawDocument(
            source_url="https://www.araiindia.com/news",
            raw_text=(
                "See More Updates Latest News ARAI Update Apr 2025 Sep 2025. "
                "Three day workshop cum training programme on BS-VI emission certification. "
                "Prithvi Raj Chavan Hon'ble Minister visited ARAI facilities. "
                "TruckJunction New Truck Prices in India 2026 Buy Trucks Tippers Trailers and Pickups. "
                "Launched in June 2021, our goal is simple: to be your one stop solution."
            ),
            metadata={},
        ),
        RawDocument(
            source_url="https://www.ashokleyland.com/press",
            raw_text=(
                "Ashok Leyland showcased its future electric truck concept at Auto Expo. "
                "The upcoming electric cargo truck is expected to support urban freight fleets."
            ),
            metadata={},
        ),
    ]

    models = service._upcoming_models("Ashok Leyland", docs)

    assert len(models) == 1
    assert "workshop" not in models[0].description.lower()
    assert "TruckJunction" not in models[0].name
    assert "electric" in models[0].description.lower()


def test_verified_upcoming_models_uses_groq_cleaned_candidates(monkeypatch) -> None:
    service = PortfolioIntelligenceService()
    docs = [
        RawDocument(
            source_url="https://www.ashokleyland.com/press",
            raw_text="Ashok Leyland will launch an upcoming electric cargo truck for urban freight fleets.",
            metadata={},
        )
    ]

    async def fake_groq(_oem, candidates):
        assert candidates
        return [
            UpcomingModel(
                name="Ashok Leyland Electric Cargo Truck",
                vehicle_type="Electric cargo truck",
                expected_launch="Not publicly confirmed",
                description="Future electric cargo truck for urban freight.",
                source_url="https://www.ashokleyland.com/press",
                confidence=91,
            )
        ]

    monkeypatch.setattr(service, "_groq_verify_upcoming_models", fake_groq)

    models = asyncio.run(service._verified_upcoming_models("Ashok Leyland", docs))

    assert [model.name for model in models] == ["Ashok Leyland Electric Cargo Truck"]
    assert "will launch an upcoming" not in models[0].description


def _product(
    name: str, category: str, vehicle_type: str, attributes: dict[str, FactValue]
) -> ExtractedProduct:
    return ExtractedProduct(
        manufacturer="Tata Motors Commercial Vehicles",
        product_name=name,
        category=category,
        vehicle_type=vehicle_type,
        attributes=attributes,
        use_cases=["Urban logistics"],
        features=[],
        source_url="https://www.tatamotors.com/example",
    )


def _fact(
    value: str,
    source: str = "https://www.tatamotors.com/example",
    tier: int = 1,
    weight: int = 90,
    confidence: int = 100,
    method: str = "source",
) -> FactValue:
    return FactValue(
        value=value,
        source=source,
        evidence_weight=weight,
        evidence_text=value,
        source_tier=tier,
        confidence=confidence,
        recovery_method=method,
    )

```
