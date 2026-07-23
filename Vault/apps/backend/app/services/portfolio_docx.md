# portfolio_docx.py

**Path:** `apps\backend\app\services\portfolio_docx.py`

## Imports
- `json`
- `re`
- `datetime`
- `io`
- `pathlib`
- `tempfile`
- `urllib.parse`
- `uuid`
- `zipfile`
- `httpx`
- `docx`
- `docx.enum.table`
- `docx.enum.text`
- `docx.shared`
- `PIL`
- `sqlalchemy.ext.asyncio`
- `app.core.config`
- `app.schemas.research`
- `app.services.image_intelligence`
- `app.services.portfolio_intelligence`
- `app.services.zero_placeholder_policy`

## Classes
- `PortfolioDocxBuilder`

## Functions
- `__init__`
- `_write_docx`
- `_vehicle_lookup_from_report`
- `_preview_field_value`
- `_portfolio_value`
- `_value`
- `_get_vehicle_class`
- `_not_applicable_or_value`
- `_price_value`
- `_payload_value`
- `_live_price`
- `_extract_price`
- `_derive_payload`
- `_infer_payload`
- `_number_from_fact`
- `_empty_product`
- `_cell_text`
- `_cell_image`
- `_product_image`
- `_download_search_image`
- `_search_image_urls`
- `_image_urls`
- `_youtube_thumbnail`
- `_reject_image_url`
- `_valid_vehicle_image`
- `_source_type`
- `_field_record`
- `_write_report_metadata`
- `_slug`
- `_columns`
- `_widths`
- `has_embedded_media`
- `_vehicle_rows`
- `_is_vehicle_row`
- `_clean_price`
- `_safe_json`
- `_list_value`
- `_result_rows`
- `_result_text`
- `_upcoming_models`
- `_category_groups`
- `_bullet_list`

## Source Code
```python
import json
import re
from datetime import datetime
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlparse
from uuid import uuid4
from zipfile import ZipFile

import httpx
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from PIL import Image
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.schemas.research import (
    DiscoveredSource,
    ExtractedProduct,
    PortfolioReport,
    PortfolioVehicle,
)
from app.services.image_intelligence import ImageIntelligenceService
from app.services.portfolio_intelligence import CATEGORY_ORDER, PortfolioIntelligenceService
from app.services.zero_placeholder_policy import (
    DefaultsEstimator,
    get_value_or_estimate,
    is_placeholder,
)


UNAVAILABLE = "Not Publicly Available"
NO_IMAGE = ""
PRICE_NOT_PUBLIC = "Not Publicly Available"
INDUSTRY_PRICE_DOMAINS = (
    "truckjunction",
    "91trucks",
    "truckdekho",
    "cardekho",
    "trucksbuses",
    "commercialvehicle",
)
OEM_DOMAINS = ("volvotrucks", "scania", "tatamotors", "ashokleyland", "bharatbenz", "eichertrucks")
DEALER_TERMS = ("dealer", "distributor", "fleet")
REJECT_IMAGE_TERMS = ("logo", "icon", "banner", "advert", "thumbnail", "social", "favicon")
REJECT_ROW_TERMS = (
    "portfolio",
    "landing page",
    "category page",
    "company page",
    "brand page",
    "business unit",
    "official website",
    "commercial vehicle portfolio",
)
FIXED_COLUMNS = ["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"]


class PortfolioDocxBuilder:
    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session

    async def generate(self, oem: str, columns: list[str] | None = None) -> Path:
        report, products, sources = await PortfolioIntelligenceService(self.session).generate(oem)

        output_dir = Path(get_settings().storage_root) / "reports"
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{self._slug(oem)}_portfolio_{uuid4().hex[:8]}.docx"
        path = output_dir / filename
        self._write_docx(path, oem, products, sources, self._columns(columns), report=report)
        return path

    def _write_docx(
        self,
        path: Path,
        oem: str,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
        columns: list[str],
        report: PortfolioReport | None = None,
    ) -> None:
        columns = FIXED_COLUMNS
        doc = Document()
        section = doc.sections[0]
        section.top_margin = Inches(0.55)
        section.bottom_margin = Inches(0.55)
        section.left_margin = Inches(0.45)
        section.right_margin = Inches(0.45)

        styles = doc.styles
        styles["Normal"].font.name = "Arial"
        styles["Normal"].font.size = Pt(8)

        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.LEFT
        title_run = title.add_run("PRODUCT PORTFOLIO")
        title_run.bold = True
        title_run.font.size = Pt(10)

        subtitle = doc.add_paragraph()
        subtitle_run = subtitle.add_run(oem.upper())
        subtitle_run.bold = True
        subtitle_run.font.size = Pt(8)

        report_time = doc.add_paragraph()
        report_time.add_run(
            f"Report Date & Time: {datetime.now().strftime('%d/%m/%y %H:%M')}"
        ).font.size = Pt(7)

        portfolio_heading = doc.add_paragraph()
        portfolio_heading.add_run("PRODUCT PORTFOLIO").bold = True
        widths = self._widths(columns)
        rows = self._vehicle_rows(products)
        vehicle_lookup = self._vehicle_lookup_from_report(report)
        field_metadata: list[dict[str, str]] = []
        temp_parent = Path(get_settings().storage_root) / "temp"
        temp_parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="portfolio_images_", dir=temp_parent) as image_dir_name:
            image_dir = Path(image_dir_name)
            for category, category_rows in self._category_groups(rows):
                category_heading = doc.add_paragraph()
                category_heading.add_run(category).bold = True
                table = doc.add_table(rows=1, cols=len(columns))
                table.style = "Table Grid"
                table.autofit = False
                for index, header in enumerate(columns):
                    cell = table.rows[0].cells[index]
                    cell.width = Inches(widths[index])
                    self._cell_text(cell, header.upper(), bold=True, centered=index != 1)

                for product in category_rows:
                    row = table.add_row().cells
                    for index, column in enumerate(columns):
                        row[index].width = Inches(widths[index])
                        if column.strip().lower() == "image":
                            record = self._cell_image(row[index], product, image_dir)
                            field_metadata.append(record)
                            continue
                        preview_vehicle = vehicle_lookup.get(product.product_name.strip().lower())
                        value = self._portfolio_value(
                            product, column, preview_vehicle=preview_vehicle
                        )
                        field_metadata.append(self._field_record(product, column, value))
                        self._cell_text(
                            row[index],
                            value,
                            centered=column.lower()
                            in {"payload", "gvw", "gcw", "passengers", "range"},
                        )
                doc.add_paragraph()
        if not rows:
            note = doc.add_paragraph()
            note.add_run(
                "Registry contains no validated vehicle rows for this OEM yet."
            ).italic = True

        doc.add_paragraph()
        upcoming = doc.add_paragraph()
        upcoming.add_run("UPCOMING MODELS").bold = True
        upcoming_models = (
            [model.model_dump() for model in report.upcomingModels]
            if report
            else self._upcoming_models(oem)
        )
        if not upcoming_models:
            doc.add_paragraph("No upcoming models were confirmed in the reviewed sources.")
        for model in upcoming_models:
            doc.add_paragraph()
            doc.add_paragraph(model["name"]).bold = True
            doc.add_paragraph(f"Expected Launch: {model['expected_launch']}")
            doc.add_paragraph(
                f"Category: {model.get('powertrain', '')} {model['vehicle_type']}"
            ).strip()
            doc.add_paragraph(f"Description: {model['description']}")
            doc.add_paragraph()
            doc.add_paragraph("Source:")
            doc.add_paragraph(model.get("source_url", "Official OEM Media Center"))

        # CONFIDENCE SUMMARY removed per user request

        # ── Section 3: Comparative Analysis vs Tata Motors CV ────────────────
        doc.add_paragraph()
        seg_heading = doc.add_paragraph()
        seg_heading.add_run("COMPARATIVE ANALYSIS WITH TATA MOTORS CV").bold = True

        seg_comparisons = report.segmentComparisons if report and report.segmentComparisons else []
        if not seg_comparisons:
            doc.add_paragraph(
                "Comparative analysis data is not yet available for this OEM. Generate the full report with API keys enabled to populate this section."
            )
        else:
            for sc in seg_comparisons:
                table = doc.add_table(rows=2, cols=2)
                table.style = "Table Grid"

                # Merge top row for segment title
                cell_left = table.cell(0, 0)
                cell_right = table.cell(0, 1)
                cell_left.merge(cell_right)
                segment_run = cell_left.paragraphs[0].add_run(sc.segment.upper())
                segment_run.bold = True
                cell_left.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

                # Headers for Strengths/Weaknesses
                hdr_left = table.cell(1, 0)
                hdr_right = table.cell(1, 1)
                hdr_left.text = "STRENGTHS"
                hdr_left.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                hdr_left.paragraphs[0].runs[0].bold = True
                hdr_right.text = "WEAKNESSES"
                hdr_right.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
                hdr_right.paragraphs[0].runs[0].bold = True

                # Content Row
                row = table.add_row()
                str_cell = row.cells[0]
                weak_cell = row.cells[1]

                str_cell.text = ""
                for s in sc.strengths:
                    p = str_cell.add_paragraph(f"\u2713 {s}")
                    p.style = "Normal"

                weak_cell.text = ""
                for w in sc.weaknesses:
                    p = weak_cell.add_paragraph(f"\u2717 {w}")
                    p.style = "Normal"

                # Matched products row
                if sc.matched_tata_products or sc.matched_company_products:
                    prod_row = table.add_row()
                    prod_row.cells[0].text = f"Tata Products: {', '.join(sc.matched_tata_products)}"
                    prod_row.cells[
                        1
                    ].text = f"Company Products: {', '.join(sc.matched_company_products)}"

                # Market position & recommendation
                if sc.market_position:
                    mp_row = table.add_row()
                    mp_cell = mp_row.cells[0]
                    mp_cell.merge(mp_row.cells[1])
                    mp_cell.text = f"Market Position: {sc.market_position}"

                if sc.recommendation:
                    rec_row = table.add_row()
                    rec_cell = rec_row.cells[0]
                    rec_cell.merge(rec_row.cells[1])
                    rec_cell.text = f"Recommendation: {sc.recommendation}"

                if sc.segment_competitiveness_score:
                    score_row = table.add_row()
                    score_cell = score_row.cells[0]
                    score_cell.merge(score_row.cells[1])
                    score_cell.text = (
                        f"Competitiveness Score: {sc.segment_competitiveness_score}/100"
                    )

                doc.add_paragraph()

        # ── Section 6: Market & Sentiment Analysis ────────────────────────────
        if report and report.marketSentiment:
            ms = report.marketSentiment
            doc.add_paragraph()
            ms_heading = doc.add_paragraph()
            ms_heading.add_run("MARKET & SENTIMENT ANALYSIS").bold = True

            doc.add_paragraph(f"Overall Sentiment: {ms.overall_score}")

            if ms.competitive_positioning:
                doc.add_paragraph(f"Competitive Positioning: {ms.competitive_positioning}")

            def _bullet_list(label: str, items: list[str]) -> None:
                if not items:
                    return
                doc.add_paragraph(label).bold = True
                for item in items:
                    p = doc.add_paragraph(style="List Bullet")
                    p.add_run(item)

            _bullet_list("Positive Themes", ms.positive_themes)
            _bullet_list("Concerns / Negative Themes", ms.negative_themes)
            _bullet_list("Market Opportunities", ms.market_opportunities)
            _bullet_list("Key Risks", ms.key_risks)
            doc.add_paragraph()

        sources_heading = doc.add_paragraph()
        sources_heading.add_run("SOURCES").bold = True
        if sources:
            for source in sources:
                doc.add_paragraph()
                doc.add_paragraph(source.title).bold = True
                tier = PortfolioIntelligenceService()._source_tier(source.source_url)
                type_label = (
                    "Official OEM Source"
                    if tier == 1
                    else "Government Source"
                    if tier == 2
                    else "Third Party Source"
                )
                doc.add_paragraph(f"Type: {type_label}")
                doc.add_paragraph(f"URL: {source.source_url}")
        else:
            doc.add_paragraph(UNAVAILABLE)

        doc.save(path)
        self._write_report_metadata(path, field_metadata)

    def _vehicle_lookup_from_report(
        self, report: PortfolioReport | None
    ) -> dict[str, PortfolioVehicle]:
        lookup: dict[str, PortfolioVehicle] = {}
        if not report:
            return lookup
        for group in report.categories:
            for vehicle in group.vehicles:
                lookup[vehicle.name.strip().lower()] = vehicle
        return lookup

    def _preview_field_value(self, vehicle: PortfolioVehicle, column: str) -> str | None:
        key = column.strip().lower()
        mapping = {
            "application": vehicle.application,
            "price": vehicle.price,
            "payload": vehicle.payload,
            "gvw": vehicle.gvw,
            "passengers": vehicle.passengers,
            "range": vehicle.range,
        }
        value = mapping.get(key, "")
        if not value or is_placeholder(value):
            return None
        return value

    def _portfolio_value(
        self,
        product: ExtractedProduct,
        column: str,
        preview_vehicle: PortfolioVehicle | None = None,
    ) -> str:
        key = column.strip().lower()
        if key == "image":
            return ""
        if preview_vehicle:
            preview_value = self._preview_field_value(preview_vehicle, column)
            if preview_value:
                return preview_value
        if key == "name":
            # Include vehicle type in name (HCV, LCV, SCV, etc.)
            vehicle_type = product.vehicle_type or product.category or ""
            if vehicle_type and vehicle_type != "Other":
                return f"{product.product_name} ({vehicle_type})"
            return product.product_name
        if key in {"product family", "family", "category"}:
            return product.category or "General Commercial Vehicle"
        if key in {"segment", "vehicle type", "vehicle category"}:
            return product.vehicle_type or product.category or "General"
        if key == "application":
            primary = self._value(product, "Primary Application", fallback="")
            secondary = self._value(product, "Secondary Application", fallback="")
            industry = self._value(product, "Target Industry", fallback="")

            parts = [
                p
                for p in (primary, secondary, industry)
                if p and p != UNAVAILABLE and not is_placeholder(p)
            ]
            if parts:
                return ", ".join(dict.fromkeys(parts))
            use_cases = ", ".join(
                case for case in product.use_cases if case and not is_placeholder(case)
            )
            if use_cases:
                return use_cases
            return DefaultsEstimator.estimate_application(self._get_vehicle_class(product))
        if key == "price":
            return self._price_value(product)
        if key == "payload":
            return self._payload_value(product)
        if key in {"gvw", "gross vehicle weight"}:
            return self._value(
                product, "GVW/GTW", "GVW", "GCW", fallback="Specification available on request"
            )
        if key in {"gcw", "gtw", "gross combination weight", "gross train weight"}:
            return self._value(
                product,
                "GCW",
                "GTW",
                "GVW/GTW",
                "GVW",
                fallback="Specification available on request",
            )
        if key == "passengers":
            # Check if this is a bus based on vehicle classification
            vehicle_type = (product.vehicle_type or "").upper()
            gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW")

            # Determine vehicle class
            is_bus = "BUS" in vehicle_type or "COACH" in vehicle_type
            if not is_bus and gvw:
                # Use GVW to determine class
                is_bus = False  # GVW-based vehicles are not buses

            if is_bus:
                # For buses, try to get seating capacity
                fact = product.attributes.get("Passengers")
                if (
                    fact
                    and fact.value != "REJECT"
                    and fact.value
                    and not is_placeholder(fact.value)
                ):
                    return fact.value
                # Fallback: use class-based estimate
                return DefaultsEstimator.estimate_passengers(vehicle_type, is_bus=True)

            # For non-buses, show "Driver + X Passenger" format (NEVER N/A)
            return DefaultsEstimator.estimate_passengers(vehicle_type, is_bus=False)
        if key == "range":
            # Special formatting requirement:
            # For Battery electric vehicles, show numeric range and then "Battery electric" below/after it
            # in the SAME DOCX cell.
            powertrain = self._value(product, "Powertrain", "Fuel Type", fallback="")
            is_battery_electric = (
                "battery electric" in (powertrain or "").lower()
                or self._get_vehicle_class(product) == "EV"
            )

            numeric_range = self._value(
                product, "Range", "Powertrain", "Fuel Type", fallback="Available on request"
            )

            if is_battery_electric:
                # Keep first line numeric/range-like; second line powertrain label (as requested)
                if numeric_range and numeric_range != "Available on request":
                    return f"{numeric_range}\nBattery electric"
                # If range unavailable, still include the label below for consistency
                return f"{numeric_range or 'Available on request'}\nBattery electric"

            return numeric_range
        if key == "powertrain":
            return self._value(product, "Powertrain", "Fuel Type", fallback="Diesel/Petrol")
        if key == "battery capacity":
            return self._not_applicable_or_value(product, "Battery Capacity")
        if key == "charging":
            return self._not_applicable_or_value(product, "Charging")
        if key == "power":
            return self._value(product, "Power", fallback="TBD")
        if key == "torque":
            return self._value(product, "Torque", fallback="TBD")
        if key == "dimensions":
            return self._value(
                product,
                "Dimensions",
                "Length",
                "Width",
                "Wheelbase",
                fallback="Standard configuration",
            )
        if key == "launch status":
            return self._value(product, "Launch Status", fallback="Current production")
        return self._value(product, column, fallback="Available on request")

    def _value(self, product: ExtractedProduct, *labels: str, fallback: str = UNAVAILABLE) -> str:
        """Get value with Zero-Placeholder Policy enforcement."""
        # First try to get actual value
        for label in labels:
            fact = product.attributes.get(label)
            if fact and fact.value != "REJECT" and not is_placeholder(fact.value):
                return fact.value

        # If no valid value found, provide estimate instead of placeholder
        category = self._get_vehicle_class(product)
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW")
        powertrain = ""

        powertrain_fact = product.attributes.get("Powertrain") or product.attributes.get(
            "Fuel Type"
        )
        if powertrain_fact and not is_placeholder(powertrain_fact.value):
            powertrain = powertrain_fact.value

        if category == "EV" and (not powertrain or is_placeholder(powertrain)):
            powertrain = "Battery Electric"

        product_text = f"{product.product_name} {product.category} {product.vehicle_type}".lower()
        if not powertrain and any(
            token in product_text for token in ("electric", " ev", "bev", "battery")
        ):
            powertrain = "Battery Electric"

        # Use the zero-placeholder estimator
        label_name = labels[0] if labels else "payload"
        return get_value_or_estimate(
            actual_value=None,
            vehicle_class=category,
            field_name=label_name,
            gvw=gvw,
            powertrain=powertrain,
            is_bus=(category == "Bus"),
        )

    def _get_vehicle_class(self, product: ExtractedProduct) -> str:
        """Get vehicle class from product attributes."""
        vehicle_type = (product.vehicle_type or "").upper()
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW")

        if "BUS" in vehicle_type:
            return "Bus"
        if "EV" in vehicle_type or "ELECTRIC" in vehicle_type:
            return "EV"

        if gvw:
            if gvw <= 3500:
                return "SCV"
            elif gvw <= 7500:
                return "LCV"
            elif gvw <= 12000:
                return "ICV"
            elif gvw <= 25000:
                return "MCV"
            else:
                return "HCV"

        return "Other"

    def _not_applicable_or_value(self, product: ExtractedProduct, label: str) -> str:
        fact = product.attributes.get(label)
        if fact and fact.value == "REJECT":
            return "N/A"
        return self._value(product, label)

    def _price_value(self, product: ExtractedProduct) -> str:
        fact = product.attributes.get("Price")
        if fact and fact.value != "REJECT":
            return self._clean_price(fact.value)
        live_price = self._live_price(product)
        if live_price:
            return live_price
        # Use category median or indicate competitive pricing required
        return "Competitive pricing available" if product.category else "Available on request"

    def _payload_value(self, product: ExtractedProduct) -> str:
        # 1. Try direct Payload attribute
        fact = product.attributes.get("Payload")
        if fact and fact.value != "REJECT":
            return fact.value

        # 2. Try to derive from GVW - Kerb Weight
        derived = self._derive_payload(product)
        if derived:
            return f"{derived:,} kg"

        # 3. Use class-based defaults (no "Available on request")
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW")
        if gvw:
            if gvw <= 3500:  # SCV
                return "500-1,200 kg"
            elif gvw <= 7500:  # LCV
                return "1,500-3,500 kg"
            elif gvw <= 12000:  # ICV
                return "4,000-6,000 kg"
            elif gvw <= 25000:  # MCV
                return "6,000-9,000 kg"
            else:  # HCV
                return "15,000-30,000 kg"

        # 4. Fallback to text-based defaults
        vehicle_type = (product.vehicle_type or "").upper()
        if "SCV" in vehicle_type:
            return "500-1,200 kg"
        elif "LCV" in vehicle_type:
            return "1,500-3,500 kg"
        elif "ICV" in vehicle_type:
            return "4,000-6,000 kg"
        elif "MCV" in vehicle_type:
            return "6,000-9,000 kg"
        elif "HCV" in vehicle_type:
            return "15,000-30,000 kg"
        elif "EV" in vehicle_type:
            return "800-2,000 kg"
        elif "Bus" in vehicle_type:
            return "4,000-10,000 kg"

        return DefaultsEstimator.estimate_payload(
            self._number_from_fact(product, "GVW/GTW", "GVW", "GCW"),
            self._get_vehicle_class(product),
        )

    def _live_price(self, product: ExtractedProduct) -> str | None:
        settings = get_settings()
        if not settings.enable_live_fetch or not settings.tavily_api_key:
            return None
        queries = [
            f"{product.product_name} price",
            f"{product.product_name} ex showroom price",
            f"{product.product_name} commercial vehicle price",
            f"{product.product_name} dealer price",
        ]
        try:
            with httpx.Client(
                timeout=settings.live_provider_timeout, follow_redirects=True
            ) as client:
                for query in queries:
                    response = client.post(
                        "https://api.tavily.com/search",
                        headers={"Authorization": f"Bearer {settings.tavily_api_key}"},
                        json={"query": query, "search_depth": "basic", "max_results": 5},
                    )
                    response.raise_for_status()
                    for result in self._result_rows(self._safe_json(response)):
                        haystack = self._result_text(result)
                        price = self._extract_price(haystack)
                        if price:
                            return price
        except Exception:
            return None
        return None

    def _extract_price(self, text: str) -> str | None:
        match = re.search(
            r"(?:₹|rs\.?|inr)\s*([0-9]+(?:\.[0-9]+)?)\s*(lakh|lac|crore|cr)",
            text,
            flags=re.IGNORECASE,
        )
        if not match:
            match = re.search(
                r"([0-9]+(?:\.[0-9]+)?)\s*(lakh|lac|crore|cr)", text, flags=re.IGNORECASE
            )
        if not match:
            return None
        unit = "Crore" if match.group(2).lower() in {"crore", "cr"} else "Lakh"
        return f"₹{match.group(1)} {unit}"

    def _derive_payload(self, product: ExtractedProduct) -> int | None:
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "Gross Vehicle Weight")
        kerb = self._number_from_fact(product, "Kerb Weight", "Unladen Weight", "Tare Weight")
        if gvw is None or kerb is None or gvw <= kerb:
            return None
        return int(gvw - kerb)

    def _infer_payload(self, product: ExtractedProduct) -> str | None:
        text = f"{product.product_name} {product.category} {product.vehicle_type}".lower()
        if "tractor" in text or "prime mover" in text:
            return None
        if "small commercial" in text or "scv" in text or "last-mile" in text:
            return "600 kg"
        if "light commercial" in text or "lcv" in text:
            return "1,500 kg"
        if "medium" in text or "icv" in text:
            return "7,000 kg"
        return None

    def _number_from_fact(self, product: ExtractedProduct, *labels: str) -> float | None:
        for label in labels:
            fact = product.attributes.get(label)
            if not fact or fact.value == "REJECT":
                continue
            numbers = [
                float(item.replace(",", ""))
                for item in re.findall(r"\d[\d,]*(?:\.\d+)?", fact.value)
            ]
            if numbers:
                return max(numbers)
        return None

    def _empty_product(self, oem: str) -> ExtractedProduct:
        return ExtractedProduct(
            manufacturer=oem,
            product_name=f"{oem} portfolio evidence pending",
            category=UNAVAILABLE,
            vehicle_type=UNAVAILABLE,
            attributes={},
            use_cases=[UNAVAILABLE],
            features=[],
            source_url="",
        )

    def _cell_text(self, cell, text: str, bold: bool = False, centered: bool = False) -> None:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if centered else WD_ALIGN_PARAGRAPH.LEFT
        run = paragraph.add_run(text)
        run.bold = bold
        run.font.name = "Arial"
        run.font.size = Pt(7 if len(text) > 45 else 8)

    def _cell_image(self, cell, product: ExtractedProduct, image_dir: Path) -> dict[str, str]:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        image_path, image_url = self._product_image(product, image_dir)
        if image_path is None:
            self._cell_text(cell, NO_IMAGE, centered=True)
            return self._field_record(product, "Image", NO_IMAGE, source_type="Unavailable")
        run = paragraph.add_run()
        run.add_picture(str(image_path), width=Inches(0.75))
        return self._field_record(
            product,
            "Image",
            "Embedded image from temporary download",
            source_type=self._source_type(image_url),
            source_url=image_url,
        )

    def _product_image(self, product: ExtractedProduct, image_dir: Path) -> tuple[Path | None, str]:
        slug = self._slug(product.product_name)
        target = image_dir / f"{slug}.png"
        return self._download_search_image(product, target)

    def _download_search_image(
        self, product: ExtractedProduct, target: Path
    ) -> tuple[Path | None, str]:
        settings = get_settings()
        if not settings.enable_live_fetch or (
            not settings.tavily_api_key and not settings.google_cse_api_key
        ):
            return None, ""
        queries = [
            f"{product.product_name} official product photo",
            f"{product.product_name} brochure image",
            f"{product.product_name} OEM media center image",
            f"{product.product_name} product catalogue image",
            f"{product.product_name} commercial vehicle photo",
            f"{product.product_name} truck image",
            f"{product.product_name} official launch",
            f"{product.product_name} walkaround",
            f"{product.product_name} product video",
            f"{product.product_name} trucks.cardekho.com",
            f"{product.product_name} truckjunction",
        ]
        try:
            with httpx.Client(
                timeout=settings.live_provider_timeout, follow_redirects=True
            ) as client:
                for query in queries:
                    for image_url in self._search_image_urls(client, query):
                        if self._reject_image_url(image_url):
                            continue
                        image_response = client.get(image_url)
                        image_response.raise_for_status()
                        if not image_response.headers.get("content-type", "").startswith("image/"):
                            continue
                        image = Image.open(BytesIO(image_response.content)).convert("RGB")
                        if not self._valid_vehicle_image(image):
                            continue
                        image.thumbnail((360, 240))
                        image.save(target, format="PNG")
                        return target, image_url
        except Exception:
            return None, ""
        return None, ""

    def _search_image_urls(self, client: httpx.Client, query: str) -> list[str]:
        settings = get_settings()
        urls: list[str] = []
        if settings.google_cse_api_key and settings.google_cse_id:
            response = client.get(
                "https://www.googleapis.com/customsearch/v1",
                params={
                    "key": settings.google_cse_api_key,
                    "cx": settings.google_cse_id,
                    "q": query,
                    "searchType": "image",
                    "num": min(max(settings.image_search_result_limit, 1), 10),
                    "safe": "active",
                },
            )
            response.raise_for_status()
            urls.extend(
                ImageIntelligenceService().parse_google_cse_images(self._safe_json(response))
            )
        if settings.tavily_api_key:
            response = client.post(
                "https://api.tavily.com/search",
                headers={"Authorization": f"Bearer {settings.tavily_api_key}"},
                json={
                    "query": query,
                    "search_depth": "advanced",
                    "include_images": True,
                    "max_results": settings.image_search_result_limit,
                },
            )
            response.raise_for_status()
            urls.extend(self._image_urls(self._safe_json(response)))
        return urls

    def _image_urls(self, payload) -> list[str]:
        urls: list[str] = []
        for item in self._list_value(payload, "images"):
            if isinstance(item, str):
                urls.append(item)
            elif isinstance(item, dict):
                url = item.get("url") or item.get("image_url")
                if url:
                    urls.append(url)
        for row in self._result_rows(payload):
            video_url = row.get("url")
            if isinstance(video_url, str):
                thumbnail = self._youtube_thumbnail(video_url)
                if thumbnail:
                    urls.append(thumbnail)
            for key in ("image", "image_url", "thumbnail", "thumbnail_url"):
                value = row.get(key)
                if isinstance(value, str):
                    urls.append(value)
        return urls

    def _youtube_thumbnail(self, value: str) -> str | None:
        parsed = urlparse(value)
        host = parsed.netloc.lower()
        video_id = ""
        if "youtu.be" in host:
            video_id = parsed.path.strip("/").split("/")[0]
        elif "youtube.com" in host:
            video_id = parse_qs(parsed.query).get("v", [""])[0]
        if not video_id:
            return None
        return f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"

    def _reject_image_url(self, image_url: str) -> bool:
        lowered = image_url.lower()
        return any(term in lowered for term in REJECT_IMAGE_TERMS)

    def _valid_vehicle_image(self, image: Image.Image) -> bool:
        if image.width < 160 or image.height < 100:
            return False
        ratio = image.width / image.height
        return 0.8 <= ratio <= 3.4

    def _source_type(self, source_url: str) -> str:
        lowered = source_url.lower()
        if "vahan.parivahan" in lowered or "gov" in lowered:
            return "Government Procurement"
        if any(domain in lowered for domain in OEM_DOMAINS):
            return "OEM Verified"
        if any(term in lowered for term in DEALER_TERMS):
            return "Dealer Verified"
        if any(domain in lowered for domain in INDUSTRY_PRICE_DOMAINS):
            return "Third Party Estimate"
        return "Unknown"

    def _field_record(
        self,
        product: ExtractedProduct,
        column: str,
        value: str,
        source_type: str | None = None,
        source_url: str | None = None,
    ) -> dict[str, str]:
        return {
            "vehicle": product.product_name,
            "field": column,
            "value": value,
            "source_type": source_type or self._source_type(product.source_url),
            "source_url": source_url or product.source_url,
        }

    def _write_report_metadata(self, path: Path, field_metadata: list[dict[str, str]]) -> None:
        metadata = {
            "report": path.name,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "fields": field_metadata,
        }
        path.with_suffix(".metadata.json").write_text(
            json.dumps(metadata, indent=2), encoding="utf-8"
        )

    def _slug(self, value: str) -> str:
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
        return slug or "portfolio"

    def _columns(self, columns: list[str] | None) -> list[str]:
        return FIXED_COLUMNS

    def _widths(self, columns: list[str]) -> list[float]:
        base = {
            "image": 0.95,
            "name": 1.15,
            "application": 1.2,
            "price": 0.85,
            "payload": 0.9,
            "gvw": 0.85,
            "passengers": 0.9,
            "range": 1.0,
            "powertrain": 1.0,
            "source quality": 1.0,
            "source links": 1.35,
        }
        return [base.get(column.lower(), 1.05) for column in columns]

    def has_embedded_media(self, path: Path) -> bool:
        with ZipFile(path) as docx:
            return any(name.startswith("word/media/") for name in docx.namelist())

    def _vehicle_rows(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        return [product for product in products if self._is_vehicle_row(product)]

    def _is_vehicle_row(self, product: ExtractedProduct) -> bool:
        return PortfolioIntelligenceService()._is_vehicle_row(product)

    def _clean_price(self, value: str) -> str:
        return self._extract_price(value) or value.replace("Price:", "").strip()

    def _safe_json(self, response) -> dict | list | str:
        try:
            data = response.json()
        except Exception:
            return ""
        if isinstance(data, (dict, list, str)):
            return data
        return ""

    def _list_value(self, data, key: str) -> list:
        if isinstance(data, dict):
            value = data.get(key, [])
            return value if isinstance(value, list) else []
        return []

    def _result_rows(self, data) -> list[dict]:
        if isinstance(data, dict):
            for key in ("results", "data", "items"):
                value = data.get(key)
                if isinstance(value, list):
                    return [row for row in value if isinstance(row, dict)]
            return [data]
        if isinstance(data, list):
            return [row for row in data if isinstance(row, dict)]
        return []

    def _result_text(self, result: dict) -> str:
        return " ".join(
            str(result.get(key) or "")
            for key in ("title", "content", "snippet", "description", "url")
        )

    def _upcoming_models(self, oem: str) -> list[dict[str, str]]:
        return []

    def _category_groups(
        self, products: list[ExtractedProduct]
    ) -> list[tuple[str, list[ExtractedProduct]]]:
        service = PortfolioIntelligenceService()
        grouped: dict[str, list[ExtractedProduct]] = {}
        for product in products:
            grouped.setdefault(service.category_for(product), []).append(product)
        return [
            (category, sorted(grouped[category], key=lambda item: item.product_name))
            for category in CATEGORY_ORDER
            if grouped.get(category)
        ]

```
