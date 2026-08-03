# testing_docx.py

**Path:** `apps\backend\app\services\testing_docx.py`

## Imports
- `json`
- `re`
- `datetime`
- `pathlib`
- `uuid`
- `docx`
- `docx.enum.text`
- `docx.shared`
- `sqlalchemy.ext.asyncio`
- `app.core.config`
- `app.schemas.research`
- `app.services.portfolio_docx`
- `app.services.portfolio_intelligence`

## Classes
- `TestingDocxBuilder`

## Functions
- `__init__`
- `_heading`
- `_section_heading`
- `_meta_line`
- `_plain_text`
- `_titleize`

## Source Code
```python
import json
import re
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.schemas.research import PortfolioReport, TestingDocxRequest
from app.services.portfolio_docx import FIXED_COLUMNS
from app.services.portfolio_intelligence import PortfolioIntelligenceService


class TestingDocxBuilder:
    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session

    async def generate(self, request: TestingDocxRequest) -> Path:
        output_dir = Path(get_settings().storage_root) / "reports"
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = f"testing_workflow_{uuid4().hex[:8]}.docx"
        path = output_dir / filename

        portfolio_report = await self._portfolio_report(request)
        doc = Document()
        section = doc.sections[0]
        section.top_margin = Inches(0.55)
        section.bottom_margin = Inches(0.55)
        section.left_margin = Inches(0.45)
        section.right_margin = Inches(0.45)

        styles = doc.styles
        styles["Normal"].font.name = "Arial"
        styles["Normal"].font.size = Pt(9)

        self._heading(doc, "PRODUCT PORTFOLIO AGENT - AUTOMATED TESTING REPORT")
        self._meta_line(doc, f"Generated: {datetime.now().strftime('%d/%m/%y %H:%M')}")
        started = request.timestamps.get("startedAt", "")
        completed = request.timestamps.get("completedAt", "")
        if started or completed:
            self._meta_line(doc, f"Workflow window: {started or 'n/a'} to {completed or 'n/a'}")

        self._section_heading(doc, "TESTING QUERIES")
        queries = request.metadata.get("queries") or {}
        if isinstance(queries, dict):
            for label, query in queries.items():
                if query:
                    doc.add_paragraph(f"{self._titleize(str(label))}: {query}")
        else:
            doc.add_paragraph("No query metadata supplied.")

        self._section_heading(doc, "CONVERSATION TRANSCRIPT")
        if request.conversation:
            for turn in request.conversation:
                role = str(turn.get("role", "unknown")).upper()
                content = self._plain_text(turn.get("content", ""))
                if not content:
                    continue
                paragraph = doc.add_paragraph()
                paragraph.add_run(f"{role}: ").bold = True
                paragraph.add_run(content[:4000])
        else:
            doc.add_paragraph("No conversation turns were captured.")

        self._section_heading(doc, "RESEARCH REPORTS")
        if request.reports:
            for index, report in enumerate(request.reports, start=1):
                doc.add_paragraph()
                query = self._plain_text(report.get("query", f"Report {index}"))
                answer = self._plain_text(report.get("answer", ""))
                summary = self._plain_text(report.get("executiveSummary", ""))
                recommendation = self._plain_text(report.get("recommendation", ""))
                doc.add_paragraph(query).bold = True
                if summary:
                    doc.add_paragraph(f"Executive summary: {summary}")
                if answer:
                    doc.add_paragraph(answer[:6000])
                if recommendation:
                    doc.add_paragraph(f"Recommendation: {recommendation}")
                findings = report.get("keyFindings") or []
                if isinstance(findings, list) and findings:
                    doc.add_paragraph("Key findings:")
                    for finding in findings[:8]:
                        if isinstance(finding, dict):
                            text = " | ".join(
                                f"{key}: {value}" for key, value in finding.items() if value
                            )
                            if text:
                                doc.add_paragraph(text, style="List Bullet")
        else:
            doc.add_paragraph("No structured research reports were captured.")

        self._section_heading(doc, "PORTFOLIO TEST DATA")
        portfolio_oem = str(request.metadata.get("portfolioOem") or "Not specified")
        portfolio_filename = str(request.metadata.get("portfolioFilename") or "n/a")
        doc.add_paragraph(f"Portfolio OEM: {portfolio_oem}")
        doc.add_paragraph(f"Portfolio DOCX filename: {portfolio_filename}")

        if portfolio_report and portfolio_report.categories:
            for group in portfolio_report.categories:
                doc.add_paragraph()
                doc.add_paragraph(group.category).bold = True
                table = doc.add_table(rows=1, cols=len(FIXED_COLUMNS))
                table.style = "Table Grid"
                for index, header in enumerate(FIXED_COLUMNS):
                    cell = table.rows[0].cells[index]
                    cell.text = header.upper()
                for vehicle in group.vehicles:
                    row = table.add_row().cells
                    values = [
                        "",
                        vehicle.name,
                        vehicle.application,
                        vehicle.price,
                        vehicle.payload,
                        vehicle.gvw,
                        vehicle.passengers,
                        vehicle.range,
                    ]
                    for index, value in enumerate(values):
                        row[index].text = value or "Not Publicly Available"
                doc.add_paragraph()
        else:
            doc.add_paragraph("Portfolio preview data was not available for this testing run.")

        self._section_heading(doc, "WORKFLOW METADATA")
        metadata = {
            key: value
            for key, value in request.metadata.items()
            if key not in {"portfolioPreview", "queries"}
        }
        doc.add_paragraph(json.dumps(metadata, indent=2, default=str)[:5000])

        doc.save(path)
        return path

    async def _portfolio_report(self, request: TestingDocxRequest) -> PortfolioReport | None:
        preview = request.metadata.get("portfolioPreview")
        if isinstance(preview, dict) and preview.get("categories"):
            return PortfolioReport.model_validate(preview)

        oem = str(request.metadata.get("portfolioOem") or "").strip()
        if not oem:
            return None
        report, _, _ = await PortfolioIntelligenceService(self.session).generate(oem)
        return report

    def _heading(self, doc: Document, text: str) -> None:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = Pt(12)

    def _section_heading(self, doc: Document, text: str) -> None:
        doc.add_paragraph()
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = Pt(10)

    def _meta_line(self, doc: Document, text: str) -> None:
        paragraph = doc.add_paragraph()
        paragraph.add_run(text).font.size = Pt(8)

    def _plain_text(self, value: object) -> str:
        text = str(value or "").strip()
        text = re.sub(r"[#*_`]+", "", text)
        text = re.sub(r"\s+", " ", text)
        return text

    def _titleize(self, value: str) -> str:
        return value.replace("_", " ").strip().title()

```
