import asyncio
import json
import os
from collections.abc import AsyncGenerator
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.planner import PlannerAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.agents.report_agent import ReportAgent
from app.agents.validation import FactValidator
from app.ingestion.framework import IngestionFramework
from app.repositories.knowledge_repository import KnowledgeRepository
from app.retrieval.hybrid_retrieval import HybridRetrievalService
from app.schemas.enums import SourceType
from app.schemas.research import AgentReport, QueryRequest, RetrievalDiagnostics, SourceRef
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.live_research import LiveResearchService
from app.services.storage_service import StorageService
from app.vector.vector_service import VectorService


class ResearchAgent:
    def __init__(self, session: AsyncSession | None = None) -> None:
        self.router = QueryRouter()
        self.planner = PlannerAgent()
        self.discovery = SourceDiscoveryService()
        self.web_reader = WebReader()
        self.pdf_reader = PDFReader()
        self.extractor = ExtractionAgent()
        self.validator = FactValidator()
        self.reporter = ReportAgent()
        self.storage = StorageService()
        self.vector = VectorService()
        self.ingestion = IngestionFramework()
        self.graph = KnowledgeGraphService()
        self.live = LiveResearchService()
        self.retrieval = HybridRetrievalService(self.vector, self.graph)
        self.repository = KnowledgeRepository(session) if session else None

    async def run(self, request: QueryRequest) -> AgentReport:
        report = None
        async for event in self.stream(request):
            if event["type"] == "report":
                report = AgentReport.model_validate(event["payload"])
        if report is None:
            raise RuntimeError("Research pipeline did not produce a report")
        return report

    async def stream(self, request: QueryRequest) -> AsyncGenerator[dict, None]:
        step_delay = 0 if os.getenv("PYTEST_CURRENT_TEST") else 0.5

        async def pause() -> None:
            await asyncio.sleep(step_delay)

        def log(msg: str, kind: str = "info") -> dict:
            return {
                "type": "log",
                "payload": {"ts": datetime.now().strftime("%H:%M:%S"), "msg": msg, "kind": kind},
            }

        yield log(f"> {request.query}")
        yield log("Analyzing query...")
        yield {"type": "step", "payload": {"activeStep": 0}}
        await pause()

        plan = self.router.classify(request.query)
        if "out_of_scope" in plan.filters:
            yield log("Question verified outside supported commercial-vehicle scope", "warn")
        else:
            yield log(f"Query classified as {plan.query_type.value}", "ok")
        yield log("Planning research strategy...")
        yield {"type": "step", "payload": {"activeStep": 1}}
        await pause()

        plan = self.planner.plan(plan)
        yield log(f"Research plan created with {len(plan.workflow_steps)} stages", "ok")
        yield log("Searching official sources...")
        yield {"type": "step", "payload": {"activeStep": 2}}
        await pause()

        sources = self.discovery.discover(plan)
        live_sources = await self.live.search(plan.query, plan.manufacturers[0] if plan.manufacturers else None)
        if live_sources:
            existing_urls = {source.source_url for source in sources}
            sources.extend(source for source in live_sources if source.source_url not in existing_urls)
            yield log(f"Live web search added {len(live_sources)} source candidate(s)", "ok")
        if not sources:
            yield log("No verified official sources matched this question", "warn")
        else:
            yield log(f"Discovered {len(sources)} official source(s)", "ok")
        yield log("Discovering product pages and source documents...")
        yield {"type": "step", "payload": {"activeStep": 3}}
        await pause()

        documents = []
        web_count = sum(1 for source in sources if source.source_type != SourceType.PDF)
        pdf_count = sum(1 for source in sources if source.source_type == SourceType.PDF)
        if web_count:
            yield log("Reading webpages...")
        else:
            yield log("No webpages to read for this question", "warn")
        yield {"type": "step", "payload": {"activeStep": 4}}
        await pause()
        for source in sources:
            reader = self.pdf_reader if source.source_type == SourceType.PDF else self.web_reader
            if source.source_type == SourceType.PDF and pdf_count:
                yield {"type": "step", "payload": {"activeStep": 5}}
                yield log("Reading brochures and PDFs...")
                await pause()
                pdf_count = 0
            documents.append(await reader.read(source))
            yield log(f"Read {source.source_type.value}: {source.title}", "ok")
        ingestion_records = self.ingestion.from_documents(documents)
        if ingestion_records:
            yield log(f"Normalized {len(ingestion_records)} ingestion record(s) with source provenance", "ok")
        self.storage.store_documents(documents)
        if not sources:
            yield log("No brochures or PDFs to read for this question", "warn")
            yield {"type": "step", "payload": {"activeStep": 5}}
            await pause()
        yield {"type": "step", "payload": {"activeStep": 6}}
        await pause()

        yield log("Extracting facts...")
        for doc in documents:
            await self.vector.index(doc.source_url, doc.raw_text)
        products = await self.extractor.extract(plan, documents)
        yield log(f"Extracted {len(products)} product record(s)", "ok")
        self.storage.store_extractions(products)
        yield {"type": "step", "payload": {"activeStep": 7}}
        await pause()

        yield log("Cross-validating information...")
        products = self.validator.validate(products)
        yield log("Validated extracted facts with source evidence", "ok")
        if self.repository and products:
            await self.repository.save_products(products, sources)
            yield log("Product registry updated for shared chatbot and portfolio access", "ok")
        plan.oemCoverage = self.discovery.coverage(plan, products, sources)
        if plan.oemCoverage:
            uncovered = [row for row in plan.oemCoverage if row.configured and not row.productsEvaluated]
            yield log(
                f"OEM coverage checked: {len(plan.oemCoverage) - len(uncovered)} verified, {len(uncovered)} not ingested",
                "warn" if uncovered else "ok",
            )
        yield {"type": "step", "payload": {"activeStep": 8}}
        await pause()

        yield log("Updating knowledge graph...")
        entities, relationships = self.graph.build(products)
        yield log(f"Knowledge graph updated: {len(entities)} entities, {len(relationships)} relationships", "ok")
        yield {"type": "step", "payload": {"activeStep": 9}}
        await pause()

        yield log("Assembling hybrid retrieval context...")
        retrieval_hits = await self.retrieval.retrieve(plan.query, products, limit=20)
        vector_candidates = await self.vector.search(plan.query, limit=20)
        yield log(f"Hybrid retrieval assembled {len(retrieval_hits)} context hit(s)", "ok")
        diagnostics = RetrievalDiagnostics(
            structuredResultsFound=sum(1 for hit in retrieval_hits if hit.source == "structured"),
            exactResultsFound=sum(1 for hit in retrieval_hits if hit.source == "exact"),
            vectorResultsFound=len(vector_candidates),
            graphResultsFound=sum(1 for hit in retrieval_hits if hit.source == "graph"),
            sourceCount=len(sources),
            productCount=len(products),
        )
        yield {"type": "step", "payload": {"activeStep": 10}}
        await pause()

        yield log("Generating structured answer...")
        report = self.reporter.generate(plan, products, diagnostics)
        known_source_urls = {source.url for source in report.sources}
        for source in sources:
            if source.source_url not in known_source_urls:
                report.sources.append(
                    SourceRef(
                        title=source.title,
                        url=source.source_url,
                        official=source.manufacturer != "Live Web",
                        type=source.source_type,
                        evidenceCount=1,
                    )
                )
                known_source_urls.add(source.source_url)
        live_answer = await self.live.generate_answer(plan.query, report.answer, documents, products, report.sources)
        if live_answer:
            report.answer = live_answer
            report.executiveSummary = live_answer
            yield log("LLM synthesis completed with provider fallback enabled", "ok")
        yield log("Answer generated with citations", "ok")
        yield {"type": "step", "payload": {"activeStep": 11}}
        await pause()

        yield log("Preparing source summary...")
        yield log(f"Source summary ready: {len(sources)} source(s), {len(products)} product record(s)", "ok")
        self.storage.store_report(report)
        if self.repository:
            await self.repository.save_research(report, products, sources)
        yield log("Research complete.", "ok")
        yield {"type": "step", "payload": {"activeStep": 12}}
        await pause()
        yield {"type": "report", "payload": report.model_dump(mode="json")}


def encode_event(event: dict) -> str:
    return json.dumps(event, default=str) + "\n"
