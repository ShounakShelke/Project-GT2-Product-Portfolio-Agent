# test_portfolio_docx.py

**Path:** `apps\backend\tests\test_portfolio_docx.py`

## Imports
- `json`
- `docx`
- `PIL`
- `app.core.config`
- `app.schemas.research`
- `app.services.portfolio_docx`
- `app.schemas.research`

## Classes

## Functions
- `test_portfolio_docx_embeds_downloaded_image_and_cleans_temp_files`
- `test_portfolio_docx_uses_clean_image_cell_and_derives_payload`
- `test_portfolio_docx_rejects_category_rows_and_handles_safe_payloads`
- `test_portfolio_docx_renders_separate_category_tables`
- `test_portfolio_docx_prefers_preview_vehicle_values`
- `_product`
- `_fact`
- `_has_drawing`
- `fake_download`

## Source Code
```python
import json

from docx import Document
from PIL import Image

from app.core.config import get_settings
from app.schemas.research import ExtractedProduct, FactValue
from app.services.portfolio_docx import (
    FIXED_COLUMNS,
    NO_IMAGE,
    PortfolioDocxBuilder,
)


def test_portfolio_docx_embeds_downloaded_image_and_cleans_temp_files(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setenv("ENABLE_LIVE_FETCH", "false")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    product = _product(
        attributes={
            "Payload": _fact("600 kg payload"),
            "GVW/GTW": _fact("1,840 kg gross vehicle weight"),
            "Range": _fact("154 km certified range"),
        }
    )
    output = tmp_path / "portfolio.docx"
    builder = PortfolioDocxBuilder()

    def fake_download(_product, target):
        Image.new("RGB", (320, 200), (180, 190, 205)).save(target, format="PNG")
        return target, "https://www.tatamotors.com/vehicles/ace-ev.png"

    monkeypatch.setattr(builder, "_download_search_image", fake_download)
    builder._write_docx(
        output,
        "Tata Motors Commercial Vehicles",
        [product],
        [],
        ["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"],
    )

    doc = Document(output)
    assert [cell.text for cell in doc.tables[0].rows[0].cells] == [
        column.upper() for column in FIXED_COLUMNS
    ]
    assert builder.has_embedded_media(output)
    assert _has_drawing(doc.tables[0].rows[1].cells[0])
    assert not list((tmp_path / "storage" / "temp").rglob("*.png"))
    assert output.with_suffix(".metadata.json").exists()
    metadata = json.loads(output.with_suffix(".metadata.json").read_text(encoding="utf-8"))
    image_record = next(field for field in metadata["fields"] if field["field"] == "Image")
    assert image_record["value"] == "Embedded image from temporary download"
    assert image_record["source_url"] == "https://www.tatamotors.com/vehicles/ace-ev.png"
    assert doc.tables[0].rows[1].cells[3].text == "Competitive pricing available"


def test_portfolio_docx_uses_clean_image_cell_and_derives_payload(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_LIVE_FETCH", "false")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    product = _product(
        attributes={
            "GVW/GTW": _fact("3,500 kg gross vehicle weight"),
            "Kerb Weight": _fact("1,800 kg kerb weight"),
            "Range": _fact("200 km range"),
        }
    )
    output = tmp_path / "portfolio.docx"

    builder = PortfolioDocxBuilder()
    builder._write_docx(
        output,
        "Tata Motors Commercial Vehicles",
        [product],
        [],
        ["Image", "Name", "Price", "Payload", "GVW", "Source Quality"],
    )

    doc = Document(output)
    row = doc.tables[0].rows[1].cells
    assert [cell.text for cell in doc.tables[0].rows[0].cells] == [
        column.upper() for column in FIXED_COLUMNS
    ]
    assert not builder.has_embedded_media(output)
    assert row[0].text == NO_IMAGE
    assert "No image available" not in "\n".join(cell.text for cell in row)
    assert row[3].text == "Competitive pricing available"
    assert row[4].text == "1,700 kg"
    assert "Derived Payload" not in row[4].text
    assert "Source Type" not in "\n".join(cell.text for cell in row)
    assert not list((tmp_path / "storage" / "temp").rglob("*.png"))


def test_portfolio_docx_rejects_category_rows_and_handles_safe_payloads(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setenv("ENABLE_LIVE_FETCH", "false")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    vehicle = _product(attributes={"GVW/GTW": _fact("1,840 kg gross vehicle weight")})
    category = ExtractedProduct(
        manufacturer="Tata Motors Commercial Vehicles",
        product_name="Tata Motors Commercial Vehicles Commercial Vehicle Portfolio",
        category="OEM portfolio",
        vehicle_type="Commercial vehicle portfolio",
        attributes={},
        use_cases=["Commercial mobility"],
        features=[],
        source_url="https://www.tatamotors.com/commercial-vehicles",
    )
    output = tmp_path / "portfolio.docx"

    builder = PortfolioDocxBuilder()
    builder._write_docx(
        output, "Tata Motors Commercial Vehicles", [vehicle, category], [], FIXED_COLUMNS
    )

    doc = Document(output)
    names = [row.cells[1].text for row in doc.tables[0].rows[1:]]
    paragraphs = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    assert names == ["Tata Ace EV (Battery electric last-mile truck)"]
    assert "Report Date & Time:" in paragraphs
    assert "UPCOMING MODELS" in paragraphs
    assert "SOURCES" in paragraphs
    assert "TR" + "USTABILITY" not in paragraphs
    assert "Source Created:" not in paragraphs
    assert "Last Updated:" not in paragraphs
    assert "Discovery Date:" not in paragraphs
    assert builder._image_urls("plain text") == []
    assert builder._image_urls(["bad", {"image_url": "https://example.com/truck.png"}]) == [
        "https://example.com/truck.png"
    ]


def test_portfolio_docx_renders_separate_category_tables(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_LIVE_FETCH", "false")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    scv = _product(attributes={"GVW/GTW": _fact("1,840 kg gross vehicle weight")})
    hcv = ExtractedProduct(
        manufacturer="Tata Motors Commercial Vehicles",
        product_name="Tata Signa 5530.S",
        category="Tractor-trailer",
        vehicle_type="4x2 prime mover",
        attributes={"GVW/GTW": _fact("55,000 kg GCW/GVW class")},
        use_cases=["High-tonnage freight"],
        features=[],
        source_url="https://trucks.tatamotors.com/signa",
    )
    output = tmp_path / "portfolio.docx"

    PortfolioDocxBuilder()._write_docx(
        output, "Tata Motors Commercial Vehicles", [hcv, scv], [], FIXED_COLUMNS
    )

    doc = Document(output)
    paragraphs = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    assert "SCV" in paragraphs
    assert "HCV" in paragraphs
    assert len(doc.tables) == 2
    assert [cell.text for cell in doc.tables[0].rows[0].cells] == [
        column.upper() for column in FIXED_COLUMNS
    ]


def test_portfolio_docx_prefers_preview_vehicle_values(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_LIVE_FETCH", "false")
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    product = _product(attributes={})
    from app.schemas.research import (
        PortfolioCategoryGroup,
        PortfolioReport,
        PortfolioVehicle,
        TrustScore,
    )

    report = PortfolioReport(
        oem="Tata Motors Commercial Vehicles",
        generatedAt="2026-06-18T12:00:00",
        categories=[
            PortfolioCategoryGroup(
                category="SCV",
                vehicles=[
                    PortfolioVehicle(
                        manufacturer="Tata Motors Commercial Vehicles",
                        name="Tata Ace EV",
                        category="SCV",
                        application="Urban logistics, last-mile delivery",
                        price="₹9.5 Lakh",
                        payload="600 kg",
                        gvw="1,840 kg",
                        passengers="Driver + 1 Passenger",
                        range="154 km",
                        trust=TrustScore(
                            score=90, label="Official", tiers=[1], reason="OEM evidence"
                        ),
                    )
                ],
            )
        ],
    )
    output = tmp_path / "portfolio.docx"
    PortfolioDocxBuilder()._write_docx(
        output, "Tata Motors Commercial Vehicles", [product], [], FIXED_COLUMNS, report=report
    )
    doc = Document(output)
    row = doc.tables[0].rows[1].cells
    assert row[2].text == "Urban logistics, last-mile delivery"
    assert row[4].text == "600 kg"
    assert row[5].text == "1,840 kg"


def _product(attributes: dict[str, FactValue]) -> ExtractedProduct:
    return ExtractedProduct(
        manufacturer="Tata Motors Commercial Vehicles",
        product_name="Tata Ace EV",
        category="Small commercial vehicle",
        vehicle_type="Battery electric last-mile truck",
        attributes=attributes,
        use_cases=["Last-mile delivery", "Urban logistics"],
        features=[],
        source_url="https://www.tatamotors.com/ace-ev",
    )


def _fact(value: str) -> FactValue:
    return FactValue(
        value=value,
        source="https://www.tatamotors.com/ace-ev",
        evidence_weight=90,
        evidence_text=value,
    )


def _has_drawing(cell) -> bool:
    return bool(cell._tc.xpath(".//w:drawing"))

```
