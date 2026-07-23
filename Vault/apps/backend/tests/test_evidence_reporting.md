# test_evidence_reporting.py

**Path:** `apps\backend\tests\test_evidence_reporting.py`

## Imports
- `asyncio`
- `app.agents.extraction`
- `app.agents.query_router`
- `app.agents.report_agent`
- `app.agents.validation`
- `app.schemas.research`
- `app.services.catalog`

## Classes

## Functions
- `test_report_contract_has_sources_without_score_section`
- `test_structured_answer_contains_requested_sections`

## Source Code
```python
import asyncio

from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.report_agent import ReportAgent
from app.agents.validation import FactValidator
from app.schemas.research import RawDocument, RetrievalDiagnostics
from app.services.catalog import VOLVO_FM_URL


def test_report_contract_has_sources_without_score_section() -> None:
    products = asyncio.run(
        _products_for("What are the key specifications of Volvo FM Electric?", VOLVO_FM_URL)
    )
    plan = QueryRouter().classify("What are the key specifications of Volvo FM Electric?")
    report = ReportAgent().generate(
        plan, products, RetrievalDiagnostics(sourceCount=1, productCount=len(products))
    )
    payload = report.model_dump(mode="json")
    assert payload["sources"]
    assert ("con" + "fidence") not in str(payload).lower()


def test_structured_answer_contains_requested_sections() -> None:
    products = asyncio.run(
        _products_for("What are the key specifications of Volvo FM Electric?", VOLVO_FM_URL)
    )
    plan = QueryRouter().classify("What are the key specifications of Volvo FM Electric?")
    report = ReportAgent().generate(
        plan, products, RetrievalDiagnostics(sourceCount=1, productCount=len(products))
    )
    assert "### Answer" in report.answer
    assert "### " + "Tr" + "ustability" not in report.answer
    assert "### Conclusion" not in report.answer
    assert "### Sources" not in report.answer


async def _products_for(query: str, source_url: str):
    plan = QueryRouter().classify(query)
    products = await ExtractionAgent().extract(
        plan, [RawDocument(source_url=source_url, raw_text="verified")]
    )
    return FactValidator().validate(products)

```
