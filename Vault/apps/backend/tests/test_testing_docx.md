# test_testing_docx.py

**Path:** `apps\backend\tests\test_testing_docx.py`

## Imports
- `asyncio`
- `docx`
- `app.core.config`
- `app.schemas.research`
- `app.services.testing_docx`

## Classes

## Functions
- `test_testing_docx_includes_conversation_reports_and_portfolio`

## Source Code
```python
import asyncio

from docx import Document

from app.core.config import get_settings
from app.schemas.research import TestingDocxRequest
from app.services.testing_docx import TestingDocxBuilder


def test_testing_docx_includes_conversation_reports_and_portfolio(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path / "storage"))
    get_settings.cache_clear()
    request = TestingDocxRequest(
        conversation=[
            {"role": "user", "content": "Compare Volvo FM Electric and Scania 45R Electric"},
            {
                "role": "assistant",
                "content": "Volvo FM Electric leads on range while Scania 45R Electric offers stronger payload.",
            },
        ],
        reports=[
            {
                "query": "Compare Volvo FM Electric and Scania 45R Electric",
                "answer": "Volvo FM Electric leads on range while Scania 45R Electric offers stronger payload.",
                "executiveSummary": "Both OEMs are credible for regional freight.",
                "recommendation": "Choose Volvo for range-sensitive lanes.",
                "keyFindings": [{"entity": "Volvo FM Electric", "point": "Longer certified range"}],
            }
        ],
        metadata={
            "portfolioOem": "Tata Motors Commercial Vehicles",
            "portfolioFilename": "tata_motors_portfolio.docx",
            "queries": {
                "comparison": "Compare Volvo FM Electric and Scania 45R Electric",
                "reasoning": "Which OEM has the strongest EV readiness for last-mile deployment and why?",
            },
            "portfolioPreview": {
                "oem": "Tata Motors Commercial Vehicles",
                "generatedAt": "2026-06-18T12:00:00",
                "categories": [
                    {
                        "category": "SCV",
                        "vehicles": [
                            {
                                "manufacturer": "Tata Motors Commercial Vehicles",
                                "name": "Tata Ace EV",
                                "category": "SCV",
                                "application": "Urban logistics, last-mile delivery",
                                "price": "₹9.5 Lakh",
                                "payload": "600 kg",
                                "gvw": "1,840 kg",
                                "passengers": "Driver + 1 Passenger",
                                "range": "154 km",
                                "trust": {
                                    "score": 90,
                                    "label": "Official",
                                    "tiers": [1],
                                    "reason": "OEM evidence",
                                },
                            }
                        ],
                    }
                ],
                "upcomingModels": [],
                "sources": [],
                "fleetImplications": "",
                "procurementImplications": "",
                "operationalImplications": "",
                "businessImpact": "",
                "diagnostics": {},
                "procurementAssessments": [],
                "sourceShortfall": 0,
            },
        },
        timestamps={"startedAt": "2026-06-18T11:59:00Z", "completedAt": "2026-06-18T12:01:00Z"},
    )

    output = asyncio.run(TestingDocxBuilder().generate(request))
    assert output.exists()

    doc = Document(output)
    text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    table_text = "\n".join(
        cell.text for table in doc.tables for row in table.rows for cell in row.cells
    )

    assert "AUTOMATED TESTING REPORT" in text
    assert "Compare Volvo FM Electric and Scania 45R Electric" in text
    assert "Urban logistics, last-mile delivery" in table_text
    assert "600 kg" in table_text
    assert "1,840 kg" in table_text
    assert "Tata Ace EV" in table_text

```
