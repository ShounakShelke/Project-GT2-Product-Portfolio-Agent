import asyncio
import pytest
from app.schemas.research import ExtractedProduct, FactValue, VerificationStatus
from app.services.portfolio_intelligence import PortfolioIntelligenceService
from app.services.validation.validity_tester import ValidityTester

@pytest.fixture
def base_product():
    def _create(manufacturer, product_name, category, vehicle_type):
        return ExtractedProduct(
            manufacturer=manufacturer,
            product_name=product_name,
            category=category,
            vehicle_type=vehicle_type,
            source_url="https://test.local",
            attributes={}
        )
    return _create

@pytest.mark.anyio
async def test_jupiter_wagons_lcv(base_product):
    # Test Jupiter Wagons Limited (LCV EV)
    product = base_product("Jupiter Wagons Limited", "JWL TEV 1", "EV/LCV", "light commercial vehicle")
    
    svc = PortfolioIntelligenceService(session=None)
    results = await svc._recover_missing_fields([product])
    
    assert len(results) == 1
    res = results[0]
    # LCV should have passengers set by heuristics to Driver + 1
    assert "Passengers" in res.attributes
    assert res.attributes["Passengers"].value == "Driver + 1"

@pytest.mark.anyio
async def test_hyzon_payload_derivation(base_product):
    # Test Hyzon Motors with mathematical payload derivation (GVW - Kerb Weight)
    product = base_product("Hyzon Motors", "Hyzon Class 8", "Heavy Duty", "truck")
    product.attributes["GVW"] = FactValue(value="36287 kg", source="test", evidence_weight=90, confidence=90, field_key="gvw", value_type="number", verification_status=VerificationStatus.VERIFIED)
    product.attributes["Kerb Weight"] = FactValue(value="15000 kg", source="test", evidence_weight=90, confidence=90, field_key="kerb_weight", value_type="number", verification_status=VerificationStatus.VERIFIED)

    svc = PortfolioIntelligenceService(session=None)
    results = await svc._recover_missing_fields([product])
    
    res = results[0]
    assert "Payload" in res.attributes
    assert "21287 kg" in res.attributes["Payload"].value
    assert res.attributes["Payload"].recovery_method == "calculated"

@pytest.mark.anyio
async def test_mytrah_mobility_bus(base_product):
    # Test Mytrah Mobility (Bus parsing without menu rejection noise)
    product = base_product("Mytrah Mobility", "Mytrah 12m Bus", "EV/Bus", "bus")
    
    svc = PortfolioIntelligenceService(session=None)
    results = await svc._recover_missing_fields([product])
    
    res = results[0]
    # Should NOT have passengers hardcoded to Driver + 1 since it's a bus
    # It should have triggered batched LLM or live scraping
    assert "Passengers" not in res.attributes or res.attributes["Passengers"].recovery_method != "inferred"

@pytest.mark.anyio
async def test_chanje_energy_bounds(base_product):
    # Test Chanje Energy bounds validation via ValidityTester
    product = base_product("Chanje Energy", "V8100", "EV/Van", "van")
    
    # Intentionally bad payload
    product.attributes["GVW"] = FactValue(value="7500 kg", source="test", evidence_weight=90, confidence=90, field_key="gvw", value_type="number", verification_status=VerificationStatus.VERIFIED)
    product.attributes["Payload"] = FactValue(value="8000 kg", source="test", evidence_weight=90, confidence=90, field_key="payload", value_type="number", verification_status=VerificationStatus.VERIFIED)
    
    tester = ValidityTester(threshold_score=80) # Increased threshold to ensure failure
    val_data = {
        "gvw": {"value": "7500", "unit": ""}, # Stripped kg for float casting
        "payload": {"value": "8000", "unit": ""}
    }
    result = tester.test_validity(val_data)
    
    assert not result["is_valid"]
    assert any("payload exceeds gvw" in flag.lower() or "anomaly" in flag.lower() for flag in result.get("flags", []))

@pytest.mark.anyio
async def test_wrightbus_passengers(base_product):
    # Test Wrightbus Passenger override
    product = base_product("Wrightbus", "StreetDeck Electroliner", "EV/Bus", "double decker bus")
    
    svc = PortfolioIntelligenceService(session=None)
    results = await svc._recover_missing_fields([product])
    
    res = results[0]
    # Heuristics shouldn't apply to double decker bus
    assert "Passengers" not in res.attributes or res.attributes["Passengers"].recovery_method != "inferred"
