import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.agents.validation import FactValidator
from app.core.config import get_settings
from app.schemas.enums import SourceType
from app.schemas.research import DiscoveredSource, ExtractedProduct


NOT_FOUND = "Not found in reviewed sources"


class PortfolioDocxBuilder:
    async def generate(self, oem: str, columns: list[str] | None = None) -> Path:
        plan = QueryRouter().classify(f"Generate product portfolio report for {oem}")
        discovery = SourceDiscoveryService()
        sources = discovery.discover(plan)
        documents = []
        for source in sources:
            reader = PDFReader() if source.source_type == SourceType.PDF else WebReader()
            documents.append(await reader.read(source))
        products = await ExtractionAgent().extract(plan, documents)
        products = FactValidator().validate(products)

        output_dir = Path(get_settings().storage_root) / "reports"
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{self._slug(oem)}_portfolio_{uuid4().hex[:8]}.docx"
        path = output_dir / filename
        self._write_docx(path, oem, products, sources, self._columns(columns))
        return path

    def _write_docx(
        self,
        path: Path,
        oem: str,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
        columns: list[str],
    ) -> None:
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

        meta = doc.add_paragraph()
        meta.add_run(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}").font.size = Pt(7)

        overview = doc.add_paragraph()
        overview.add_run("OEM OVERVIEW").bold = True
        doc.add_paragraph(
            f"{oem} portfolio evidence was assembled from official OEM sources and the Vahan government dashboard where applicable. "
            "Missing specifications are marked explicitly instead of inferred."
        )

        portfolio_heading = doc.add_paragraph()
        portfolio_heading.add_run("PRODUCT PORTFOLIO").bold = True
        table = doc.add_table(rows=1, cols=len(columns))
        table.style = "Table Grid"
        table.autofit = False
        widths = self._widths(columns)
        for index, header in enumerate(columns):
            cell = table.rows[0].cells[index]
            cell.width = Inches(widths[index])
            self._cell_text(cell, header.upper(), bold=True, centered=index != 1)

        rows = products or [self._empty_product(oem)]
        for product in rows:
            row = table.add_row().cells
            values = [self._portfolio_value(product, column) for column in columns]
            for index, value in enumerate(values):
                row[index].width = Inches(widths[index])
                self._cell_text(row[index], value, centered=columns[index].lower() in {"image", "payload", "gvw", "passengers", "range"})

        doc.add_paragraph()
        sources_heading = doc.add_paragraph()
        sources_heading.add_run("SOURCES").bold = True
        if sources:
            for source in sources[:12]:
                doc.add_paragraph(f"{source.title}: {source.source_url}")
        else:
            doc.add_paragraph(NOT_FOUND)

        doc.save(path)

    def _portfolio_value(self, product: ExtractedProduct, column: str) -> str:
        key = column.strip().lower()
        if key == "image":
            return f"Image lookup: Google/OEM for {product.product_name}"
        if key == "name":
            return product.product_name
        if key == "application":
            return ", ".join(product.use_cases) or self._value(product, "Use Cases")
        if key == "price":
            return self._value(product, "Price")
        if key == "payload":
            return self._value(product, "Payload")
        if key == "gvw":
            return self._value(product, "GVW/GTW", "GVW", "GCW")
        if key == "passengers":
            return self._value(product, "Passengers") if "bus" in product.vehicle_type.lower() else "N/A"
        if key == "range":
            return self._value(product, "Range", "Powertrain", "Fuel Type")
        return self._value(product, column)

    def _value(self, product: ExtractedProduct, *labels: str) -> str:
        for label in labels:
            fact = product.attributes.get(label)
            if fact and fact.value != "REJECT":
                return fact.value
        return NOT_FOUND

    def _empty_product(self, oem: str) -> ExtractedProduct:
        return ExtractedProduct(
            manufacturer=oem,
            product_name=f"{oem} portfolio evidence pending",
            category=NOT_FOUND,
            vehicle_type=NOT_FOUND,
            attributes={},
            use_cases=[NOT_FOUND],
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

    def _slug(self, value: str) -> str:
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
        return slug or "portfolio"

    def _columns(self, columns: list[str] | None) -> list[str]:
        cleaned = [column.strip() for column in columns or [] if column.strip()]
        return cleaned or ["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"]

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
        }
        return [base.get(column.lower(), 1.05) for column in columns]
