# routes.py

**Path:** `apps\backend\app\api\routes.py`

## Imports
- `collections.abc`
- `fastapi`
- `fastapi.responses`
- `pydantic`
- `sqlalchemy.ext.asyncio`
- `app.agents.research_agent`
- `app.agents.discovery`
- `app.agents.extraction`
- `app.agents.query_router`
- `app.agents.reader`
- `app.agents.validation`
- `app.core.database`
- `app.ingestion.pipeline_runner`
- `app.ingestion.scheduler`
- `app.repositories.knowledge_repository`
- `app.retrieval.hybrid_retrieval`
- `app.schemas.enums`
- `app.schemas.research`
- `app.core.config`
- `app.services.portfolio_docx`
- `app.services.portfolio_intelligence`
- `app.services.testing_docx`
- `app.services.catalog`
- `app.services.knowledge_graph`
- `app.services.oem_coverage`
- `app.services.oem_registry`
- `app.services.product_registry`
- `app.vector.vector_service`
- `app.services.graph_service`
- `app.services.graph_repository`
- `app.services.graph_sync`
- `app.services.oem_registry`

## Classes
- `CypherRequest`

## Functions
- `serialize`

## Source Code
```python
from collections.abc import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.research_agent import ResearchAgent, encode_event
from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.agents.validation import FactValidator
from app.core.database import get_session
from app.ingestion.pipeline_runner import IngestionPipelineRunner
from app.ingestion.scheduler import ContinuousIngestionScheduler
from app.repositories.knowledge_repository import KnowledgeRepository
from app.retrieval.hybrid_retrieval import HybridRetrievalService
from app.schemas.enums import SourceType
from app.schemas.research import PortfolioRequest, QueryRequest, TestingDocxRequest
from app.core.config import get_settings
from app.services.portfolio_docx import PortfolioDocxBuilder
from app.services.portfolio_intelligence import PortfolioIntelligenceService
from app.services.testing_docx import TestingDocxBuilder
from app.services.catalog import PRODUCTS, all_sources
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.oem_coverage import OemCoverageService
from app.services.oem_registry import all_oems
from app.services.product_registry import ProductRegistryService
from app.vector.vector_service import VectorService
from app.services.graph_service import GraphService
from app.services.graph_repository import GraphRepository
from app.services.graph_sync import GraphSyncService

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    settings = get_settings()

    neo4j_status = "unconfigured"
    if settings.neo4j_uri:
        try:
            graph = GraphService()
            await graph.connect()
            neo4j_status = "connected"
            await graph.close()
        except Exception:
            neo4j_status = "error"

    return {
        "status": "ok",
        "database": "configured",
        "vector": "hybrid-local-ready",
        "neo4j": neo4j_status,
        "platform": "DRAF",
        "providers": {
            "searchPrimary": settings.search_primary_provider,
            "searchSecondary": settings.search_secondary_provider,
            "llmPrimary": settings.llm_primary_provider,
            "llmFallback": settings.llm_fallback_provider,
            "tavilyConfigured": bool(settings.tavily_api_key),
            "firecrawlConfigured": bool(settings.firecrawl_api_key),
            "geminiConfigured": bool(settings.gemini_api_key),
            "groqConfigured": bool(settings.groq_api_key),
            "googleCseConfigured": bool(settings.google_cse_api_key and settings.google_cse_id),
            "geminiVisionValidationEnabled": settings.enable_gemini_vision_validation,
        },
        "scope": [oem["name"] for oem in all_oems()],
    }


@router.post("/query")
async def query(request: QueryRequest, session: AsyncSession = Depends(get_session)) -> dict:
    agent = ResearchAgent(session)
    report = await agent.run(request)
    return report.model_dump(mode="json")


@router.post("/query/stream")
async def query_stream(
    request: QueryRequest,
    session: AsyncSession = Depends(get_session),
) -> StreamingResponse:
    async def generator() -> AsyncGenerator[str, None]:
        agent = ResearchAgent(session)
        try:
            async for event in agent.stream(request):
                yield encode_event(event)
        except Exception as exc:
            yield encode_event({"type": "error", "payload": {"message": str(exc)}})

    return StreamingResponse(generator(), media_type="application/x-ndjson")


@router.get("/products")
async def products() -> list[dict]:
    return [
        {
            "manufacturer": item["manufacturer"],
            "name": item["product_name"],
            "category": item["category"],
            "vehicleType": item["vehicle_type"],
            "powertrain": item["powertrain"],
            "sourceUrl": item["source_url"],
        }
        for item in PRODUCTS
    ]


@router.get("/manufacturers")
async def manufacturers() -> list[dict]:
    return all_oems()


@router.get("/admin/oem-coverage")
async def oem_coverage() -> list[dict]:
    return [
        {
            "oem": row.oem,
            "registryName": row.registryName,
            "supportLevel": row.supportLevel,
            "supportLabel": row.supportLabel,
            "officialDomains": row.officialDomains,
            "products": row.products,
            "productsDiscovered": row.productsDiscovered,
            "productsExtracted": row.productsExtracted,
            "pdfs": row.pdfs,
            "pdfCount": row.pdfs,
            "pagesCrawled": row.pagesCrawled,
            "pageCount": row.pagesCrawled,
            "factsExtracted": row.factsExtracted,
            "coveragePercent": row.coveragePercent,
            "coverage": row.coveragePercent,
            "evidencePercent": row.evidencePercent,
            "lastCrawl": row.lastCrawl,
            "nextAction": row.nextAction,
        }
        for row in OemCoverageService().snapshots()
    ]


@router.post("/portfolio/docx")
async def portfolio_docx(
    request: PortfolioRequest, session: AsyncSession = Depends(get_session)
) -> FileResponse:
    builder = PortfolioDocxBuilder(session)
    path = await builder.generate(request.oem, request.columns)
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=path.name,
    )


@router.post("/portfolio/preview")
async def portfolio_preview(
    request: PortfolioRequest, session: AsyncSession = Depends(get_session)
) -> dict:
    report, _, _ = await PortfolioIntelligenceService(session).generate(request.oem)
    return report.model_dump(mode="json")


@router.get("/admin/discovery-status")
async def discovery_status() -> dict:
    rows = OemCoverageService().snapshots()
    return {
        "configuredOems": len(rows),
        "discoveredOems": sum(1 for row in rows if row.supportLevel >= 1),
        "ingestedOems": sum(1 for row in rows if row.supportLevel >= 2),
        "extractedOems": sum(1 for row in rows if row.supportLevel >= 3),
        "researchReadyOems": sum(1 for row in rows if row.supportLevel >= 5),
        "levels": {
            "configured": [row.oem for row in rows if row.supportLevel == 0],
            "discovered": [row.oem for row in rows if row.supportLevel >= 1],
            "ingested": [row.oem for row in rows if row.supportLevel >= 2],
            "extracted": [row.oem for row in rows if row.supportLevel >= 3],
            "researchReady": [row.oem for row in rows if row.supportLevel >= 5],
        },
    }


@router.get("/admin/discovery-plan")
async def discovery_plan() -> list[dict]:
    return OemCoverageService().discovery_plan()


@router.get("/admin/ingestion-schedule")
async def ingestion_schedule() -> list[dict]:
    return [job.__dict__ for job in ContinuousIngestionScheduler().daily_jobs()]


@router.get("/admin/ingestion-jobs")
async def ingestion_jobs(session: AsyncSession = Depends(get_session)) -> list[dict]:
    rows = await ProductRegistryService(session).list_ingestion_jobs()
    return [
        {
            "id": row.id,
            "oem": row.oem,
            "cadence": row.cadence,
            "status": row.status,
            "sourcesDiscovered": row.sources_discovered,
            "sourcesProcessed": row.sources_processed,
            "productsExtracted": row.products_extracted,
            "failedExtractions": row.failed_extractions,
            "createdAt": row.created_at.isoformat() if row.created_at else None,
            "completedAt": row.completed_at.isoformat() if row.completed_at else None,
        }
        for row in rows
    ]


@router.post("/admin/run-ingestion")
async def run_ingestion(
    oem: str | None = None, session: AsyncSession = Depends(get_session)
) -> list[dict]:
    # If frontend provided an OEM name that is not in registry, add it dynamically.
    if oem:
        from app.services.oem_registry import ensure_oem_in_registry

        ensure_oem_in_registry(oem)

    results = await IngestionPipelineRunner(session).run(oem=oem)

    registry = ProductRegistryService(session)
    for row in results:
        await registry.record_ingestion_job(
            oem=row.oem,
            cadence="manual",
            status="completed",
            sources_discovered=row.sourcesDiscovered,
            sources_processed=row.pagesRead + row.pdfsRead,
            products_extracted=row.productsExtracted,
            failed_extractions=0 if row.status in {"extracted", "discovered"} else 1,
        )
    return [row.__dict__ for row in results]


@router.get("/admin/review-queue")
async def review_queue(session: AsyncSession = Depends(get_session)) -> list[dict]:
    rows = await ProductRegistryService(session).list_review_queue()
    return [
        {
            "id": row.id,
            "productId": row.product_id,
            "reviewType": row.review_type,
            "fieldName": row.field_name,
            "proposedValue": row.proposed_value,
            "reason": row.reason,
            "status": row.status,
            "decisionValue": row.decision_value,
            "createdAt": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


@router.post("/admin/review-queue/{review_id}")
async def decide_review(
    review_id: str, payload: dict, session: AsyncSession = Depends(get_session)
) -> dict:
    status = str(payload.get("status") or "").strip().lower()
    if status not in {"approved", "rejected", "modified"}:
        raise HTTPException(
            status_code=400, detail="status must be approved, rejected, or modified"
        )
    row = await ProductRegistryService(session).decide_review(
        review_id, status, str(payload.get("decisionValue") or "")
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Review item not found")
    return {"id": row.id, "status": row.status, "decisionValue": row.decision_value}


@router.get("/admin/observability")
async def observability(session: AsyncSession = Depends(get_session)) -> dict:
    return await ProductRegistryService(session).observability()


@router.get("/admin/retrieval-diagnostics")
async def retrieval_diagnostics(query: str) -> dict:
    router_agent = QueryRouter()
    plan = router_agent.classify(query)
    discovery = SourceDiscoveryService()
    sources = discovery.discover(plan)
    documents = []
    for source in sources:
        reader = PDFReader() if source.source_type == SourceType.PDF else WebReader()
        documents.append(await reader.read(source))
    products = await ExtractionAgent().extract(plan, documents)
    products = FactValidator().validate(products)
    vector = VectorService()
    for doc in documents:
        await vector.index(doc.source_url, doc.raw_text)
    hits = await HybridRetrievalService(vector, KnowledgeGraphService()).retrieve(
        plan.query, products, limit=20
    )
    vector_candidates = await vector.search(plan.query, limit=20)
    return {
        "query": query,
        "queryType": plan.query_type.value,
        "requestedOems": plan.requestedOems,
        "structuredResultsFound": sum(1 for hit in hits if hit.source == "structured"),
        "exactResultsFound": sum(1 for hit in hits if hit.source == "exact"),
        "vectorResultsFound": len(vector_candidates),
        "graphResultsFound": sum(1 for hit in hits if hit.source == "graph"),
        "sourceCount": len(sources),
        "productCount": len(products),
        "sources": [source.source_url for source in sources],
        "products": [product.product_name for product in products],
    }


@router.get("/research/{research_id}")
async def research(research_id: str, session: AsyncSession = Depends(get_session)) -> dict:
    repo = KnowledgeRepository(session)
    row = await repo.get_research(research_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Research session not found")
    return {"id": row.id, "query": row.query, "status": row.status, "report": row.report_json}


@router.get("/sources/{product}")
async def sources(product: str) -> list[dict]:
    q = product.lower()
    matched = [
        source.model_dump(mode="json")
        for source in all_sources()
        if q in source.title.lower() or q in source.snippet.lower()
    ]
    if not matched:
        matched = [source.model_dump(mode="json") for source in all_sources()]
    return matched


@router.post("/admin/testing-docx")
async def admin_testing_docx(
    request: TestingDocxRequest, session: AsyncSession = Depends(get_session)
) -> FileResponse:
    builder = TestingDocxBuilder(session)
    path = await builder.generate(request)
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="draf_automated_test_results.docx",
    )


@router.get("/graph/health")
async def graph_health() -> dict:
    graph = GraphService()
    try:
        await graph.connect()
        counts = await graph.execute_read("MATCH (n) RETURN count(n) AS node_count")
        rels = await graph.execute_read("MATCH ()-[r]->() RETURN count(r) AS rel_count")
        return {
            "status": "ok",
            "connected": True,
            "database": graph.database,
            "nodeCount": counts[0]["node_count"] if counts else 0,
            "relationshipCount": rels[0]["rel_count"] if rels else 0,
        }
    except Exception as e:
        return {"status": "error", "connected": False, "error": str(e)}
    finally:
        await graph.close()


@router.get("/graph/summary")
async def graph_summary() -> dict:
    graph = GraphService()
    try:
        await graph.connect()
        labels = await graph.execute_read(
            "CALL db.labels() YIELD label RETURN collect(label) AS labels"
        )
        rel_types = await graph.execute_read(
            "CALL db.relationshipTypes() YIELD relationshipType RETURN collect(relationshipType) AS types"
        )
        return {
            "labels": labels[0]["labels"] if labels else [],
            "relationshipTypes": rel_types[0]["types"] if rel_types else [],
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        await graph.close()


@router.get("/graph/search")
async def graph_search(q: str, limit: int = 20) -> list[dict]:
    repo = GraphRepository()
    try:
        return await repo.find_products(q, limit=limit)
    except Exception:
        return []


@router.get("/graph/neighborhood")
async def graph_neighborhood(entity: str, depth: int = 2, limit: int = 50) -> list[dict]:
    repo = GraphRepository()
    try:
        return await repo.neighborhood(entity, depth=depth, limit=limit)
    except Exception:
        return []


@router.post("/graph/sync")
async def graph_sync() -> dict:
    sync = GraphSyncService()
    try:
        res = await sync.sync_json_if_changed("data/products.json")
        await sync.refresh_relationships()
        return {"status": "synced", "products": res.products if res else 0}
    except Exception as e:
        return {"status": "error", "message": str(e)}


CYPHER_PRESETS = [
    {
        "label": "Node count by label",
        "query": "MATCH (n) RETURN labels(n)[0] AS label, count(n) AS count ORDER BY count DESC",
    },
    {
        "label": "All OEMs",
        "query": "MATCH (o:OEM) RETURN o.name AS name, o.country AS country LIMIT 30",
    },
    {
        "label": "OEM → Products",
        "query": "MATCH (o:OEM)-[:MAKES]->(p:Product) RETURN o.name AS oem, p.name AS product, p.category AS category ORDER BY o.name LIMIT 40",
    },
    {
        "label": "Products by category",
        "query": "MATCH (p:Product) RETURN p.category AS category, count(p) AS count ORDER BY count DESC",
    },
    {
        "label": "Product details",
        "query": "MATCH (p:Product) RETURN p.name AS name, p.manufacturer AS manufacturer, p.category AS category, p.powertrain AS powertrain LIMIT 25",
    },
    {
        "label": "Relationship types",
        "query": "MATCH ()-[r]->() RETURN type(r) AS relationship, count(r) AS count ORDER BY count DESC",
    },
    {
        "label": "All nodes",
        "query": "MATCH (n) RETURN id(n) AS id, labels(n) AS labels, n.name AS name LIMIT 50",
    },
]


class CypherRequest(BaseModel):
    query: str
    params: dict = {}


@router.get("/graph/cypher-presets")
async def graph_cypher_presets() -> list[dict]:
    return CYPHER_PRESETS


@router.post("/graph/cypher")
async def graph_cypher(request: CypherRequest) -> list[dict]:
    graph = GraphService()
    try:
        await graph.connect()
        rows = await graph.execute_cypher(request.query, request.params)

        # Serialize values to JSON-safe types
        def serialize(obj):
            if hasattr(obj, "labels") and hasattr(obj, "element_id"):  # Neo4j Node
                return {
                    "_type": "node",
                    "id": obj.element_id,
                    "labels": list(obj.labels),
                    "properties": dict(obj.items()),
                }
            elif hasattr(obj, "type") and hasattr(obj, "start_node"):  # Neo4j Relationship
                return {
                    "_type": "relationship",
                    "id": obj.element_id,
                    "type": obj.type,
                    "start": obj.start_node.element_id,
                    "end": obj.end_node.element_id,
                    "properties": dict(obj.items()),
                }
            elif isinstance(obj, (list, tuple, set)):
                return [serialize(x) for x in obj]
            elif isinstance(obj, dict):
                return {k: serialize(v) for k, v in obj.items()}
            return obj

        result = []
        for row in rows:
            safe = {}
            for k, v in row.items():
                safe[k] = serialize(v)
            result.append(safe)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await graph.close()

```
