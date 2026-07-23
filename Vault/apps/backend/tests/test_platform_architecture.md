# test_platform_architecture.py

**Path:** `apps\backend\tests\test_platform_architecture.py`

## Imports
- `asyncio`
- `app.agents.extraction`
- `app.agents.oem_discovery_agent`
- `app.agents.query_router`
- `app.agents.validation`
- `app.ingestion.scheduler`
- `app.ingestion.framework`
- `app.retrieval.hybrid_retrieval`
- `app.schemas.research`
- `app.services.catalog`
- `app.services.knowledge_graph`
- `app.services.oem_coverage`
- `app.services.oem_registry`
- `scripts.draf_ingestion_pipeline`
- `app.vector.vector_service`

## Classes

## Functions
- `test_oem_registry_contains_required_companies`
- `test_ingestion_pipeline_uses_full_oem_registry`
- `test_ingestion_record_keeps_provenance`
- `test_oem_coverage_service_reports_all_34_maturity_rows`
- `test_discovery_agent_creates_registry_discovery_plan`
- `test_continuous_ingestion_scheduler_creates_daily_jobs_for_all_oems`
- `test_knowledge_graph_builds_vehicle_relationships`
- `test_hybrid_retrieval_exact_model_code_and_structured_hits`

## Source Code
```python
import asyncio

from app.agents.extraction import ExtractionAgent
from app.agents.oem_discovery_agent import OemDiscoveryAgent
from app.agents.query_router import QueryRouter
from app.agents.validation import FactValidator
from app.ingestion.scheduler import ContinuousIngestionScheduler
from app.ingestion.framework import IngestionFramework
from app.retrieval.hybrid_retrieval import HybridRetrievalService
from app.schemas.research import RawDocument
from app.services.catalog import TATA_SIGNA_PDF, VOLVO_FM_URL
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.oem_coverage import OemCoverageService
from app.services.oem_registry import all_oems
from scripts.draf_ingestion_pipeline import OEM_PROFILES
from app.vector.vector_service import VectorService


def test_oem_registry_contains_required_companies() -> None:
    names = {item["name"] for item in all_oems()}
    assert len(names) == 34
    assert "ALTIGREEN" in names
    assert "XOS TRUCKS" in names
    assert all(item["domains"] for item in all_oems())


def test_ingestion_pipeline_uses_full_oem_registry() -> None:
    assert len(OEM_PROFILES) == 34
    assert "ASHOK LEYLAND LIMITED" in OEM_PROFILES
    assert "TATA MOTORS LIMITED CV" in OEM_PROFILES


def test_ingestion_record_keeps_provenance() -> None:
    document = RawDocument(
        source_url="https://example.com/spec.pdf",
        raw_text="Battery Capacity 100 kWh",
        metadata={"title": "Spec Sheet", "manufacturer": "Example OEM", "source_type": "PDF"},
    )
    [record] = IngestionFramework().from_documents([document])
    assert record.source_url == document.source_url
    assert record.oem == "Example OEM"
    assert record.source_type == "PDF"
    assert record.content_hash
    blocks = IngestionFramework().parsed_blocks([record])
    units = IngestionFramework().retrieval_units([record])
    change = IngestionFramework().detect_change(record, previous_hash=None)
    assert blocks[0].source_url == document.source_url
    assert units[0].oem == "Example OEM"
    assert change.change_type == "new_source"


def test_oem_coverage_service_reports_all_34_maturity_rows() -> None:
    rows = OemCoverageService().snapshots()
    assert len(rows) == 34
    assert all(row.supportLevel >= 1 for row in rows)
    assert any(row.oem == "Volvo Trucks" and row.supportLevel == 5 for row in rows)
    assert any(
        row.registryName == "ASHOK LEYLAND LIMITED"
        and row.supportLabel in {"Discovered", "Research Ready"}
        for row in rows
    )


def test_discovery_agent_creates_registry_discovery_plan() -> None:
    plan = OemDiscoveryAgent().registry_discovery_plan()
    assert len(plan) == 34
    assert all(row["seedUrls"] for row in plan)
    assert any("filetype:pdf" in query for row in plan for query in row["pdfQueries"])


def test_continuous_ingestion_scheduler_creates_daily_jobs_for_all_oems() -> None:
    jobs = ContinuousIngestionScheduler().daily_jobs()
    assert len(jobs) == 34
    assert all(job.frequency == "daily" for job in jobs)
    assert any(job.phase == "discover_ingest_extract" for job in jobs)


def test_knowledge_graph_builds_vehicle_relationships() -> None:
    products = asyncio.run(
        _products_for("What are the key specifications of Volvo FM Electric?", VOLVO_FM_URL)
    )
    entities, relationships = KnowledgeGraphService().build(products)
    assert any(entity.entity_type == "OEM" and entity.name == "Volvo Trucks" for entity in entities)
    assert any(
        rel.relationship == "owns" and "volvo fm electric" in rel.object_key
        for rel in relationships
    )
    assert any(rel.relationship == "supports" for rel in relationships)


def test_hybrid_retrieval_exact_model_code_and_structured_hits() -> None:
    products = asyncio.run(
        _products_for("Tell me everything about Tata Signa 5530.S", TATA_SIGNA_PDF)
    )
    graph = KnowledgeGraphService()
    vector = VectorService()
    retrieval = HybridRetrievalService(vector, graph)
    hits = asyncio.run(retrieval.retrieve("What is the GVW of Tata Signa 5530.S?", products))
    assert any(hit.source == "exact" and "Tata Signa 5530.S" in hit.text for hit in hits)
    assert any(hit.source == "structured" and "GVW" in hit.text for hit in hits)


async def _products_for(query: str, source_url: str):
    plan = QueryRouter().classify(query)
    products = await ExtractionAgent().extract(
        plan, [RawDocument(source_url=source_url, raw_text="verified")]
    )
    return FactValidator().validate(products)

```
