# test_v04_upgrade.py

**Path:** `apps\backend\tests\test_v04_upgrade.py`

## Imports
- `pytest`
- `app.services.portfolio_intelligence`
- `app.services.vehicle_classifier`
- `app.schemas.research`

## Classes

## Functions
- `test_taxonomy_loading_and_classification`
- `test_electric_bus_classification`

## Source Code
```python
import pytest
from app.services.portfolio_intelligence import PortfolioIntelligenceService
from app.services.vehicle_classifier import VehicleClassifier
from app.schemas.research import ExtractedProduct, FactValue


@pytest.mark.asyncio
async def test_tata_motors_bypass():
    service = PortfolioIntelligenceService()
    # Test that calling _bootstrap_products with "Tata Motors CV" returns local JSON data
    products, sources, documents = await service._bootstrap_products("Tata Motors CV")

    assert len(products) > 0, "Should load products from JSON"
    assert len(documents) == 0, "Documents should be empty as scraping is bypassed"

    # Check that at least one product has attributes loaded from JSON
    first_product = products[0]
    assert first_product.manufacturer == "Tata Motors CV"
    assert first_product.product_name != "Unknown"
    assert "Payload" in first_product.attributes or "GVW" in first_product.attributes


def test_taxonomy_loading_and_classification():
    # Make sure we reset it to test loading
    VehicleClassifier._taxonomy = {}

    # Create a test product
    product = ExtractedProduct(
        manufacturer="Test",
        product_name="Test Ace",
        category="Mini Truck",  # Alias for SCV
        vehicle_type="Mini Truck",
        source_url="http://test.local",
    )

    classification = VehicleClassifier.classify(product)

    assert classification["category_code"] == "SCV"
    assert classification["normalized_category"] == "Small Commercial Vehicle"
    assert classification["parent_category"] == "Commercial Vehicle"


def test_electric_bus_classification():
    VehicleClassifier._taxonomy = {}

    product = ExtractedProduct(
        manufacturer="Test",
        product_name="Electric CityRide",
        category="Bus",
        vehicle_type="Bus",
        source_url="http://test.local",
        attributes={"Powertrain": FactValue(value="Electric", source="", evidence_weight=90)},
    )

    classification = VehicleClassifier.classify(product)

    assert classification["category_code"] == "BUS_ELECTRIC"
    assert classification["normalized_category"] == "Electric Bus"

```
