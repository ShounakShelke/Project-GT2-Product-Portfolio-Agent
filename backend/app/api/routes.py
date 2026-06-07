from collections.abc import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.research_agent import ResearchAgent, encode_event
from app.core.database import get_session
from app.ingestion.scheduler import ContinuousIngestionScheduler
from app.repositories.knowledge_repository import KnowledgeRepository
from app.schemas.research import QueryRequest
from app.services.catalog import PRODUCTS, all_sources
from app.services.oem_coverage import OemCoverageService
from app.services.oem_registry import all_oems

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "database": "configured",
        "vector": "hybrid-local-ready",
        "platform": "DRAF",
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
            "pdfs": row.pdfs,
            "pagesCrawled": row.pagesCrawled,
            "factsExtracted": row.factsExtracted,
            "coveragePercent": row.coveragePercent,
            "trustPercent": row.trustPercent,
            "lastCrawl": row.lastCrawl,
            "nextAction": row.nextAction,
        }
        for row in OemCoverageService().snapshots()
    ]


@router.get("/admin/discovery-plan")
async def discovery_plan() -> list[dict]:
    return OemCoverageService().discovery_plan()


@router.get("/admin/ingestion-schedule")
async def ingestion_schedule() -> list[dict]:
    return [job.__dict__ for job in ContinuousIngestionScheduler().daily_jobs()]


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
