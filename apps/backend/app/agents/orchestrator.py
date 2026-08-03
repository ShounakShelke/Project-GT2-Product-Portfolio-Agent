from __future__ import annotations
from app.core.cypher_templates import get_cypher_template
import asyncio
import json
import os
import time
from collections.abc import AsyncGenerator
from datetime import datetime
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.analysis import CompetitiveAnalysisAgent
from app.agents.analysis import DecisionAgent
from app.agents.discovery import SourceDiscoveryService
from app.agents.discovery import ExtractionAgent
from app.agents.analysis import GVWRecoveryAgent
from app.agents.analysis import ProcurementAnalysisAgent
from app.agents.discovery import PDFReader, WebReader
from app.agents.analysis import RecoveryOrchestrator
from app.agents.report import ReportAgent
from app.agents.report import ResponseStyleAgent
from app.agents.discovery import UpcomingModelAgent
from app.ingestion.framework import IngestionFramework
from app.repositories.knowledge_repository import KnowledgeRepository
from app.retrieval.cypher_templates import get_query, templates_for_intent
from app.retrieval.hybrid_retrieval import HybridRetrievalService
from app.schemas.enums import QueryType, SourceType
from app.schemas.research import (
    AgentReport,
    CompetitiveBenchmark,
    ConflictRecord,
    DecisionSummary,
    ProcurementAssessment,
    QueryRequest,
    RiskAssessment,
    RetrievalDiagnostics,
    SourceRef,
)
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.graph_service import GraphConfigurationError, GraphService
from app.services.live_research import LiveResearchService
from app.services.recovery.enhanced_pipeline import EnhancedRecoveryPipeline
from app.services.storage_service import StorageService
from app.services.vehicle_classifier import VehicleClassifier
from app.vector.vector_service import VectorService
from app.models.metrics import LLMUsageRecord, WebSearchUsageRecord


class OrchestratorAgent:
    """Orchestrated 16-stage commercial vehicle research pipeline (Phase-4/5).

    Stage order:
     0  Query Classification
     1  Research Planning
     2  Source Discovery
     3  Web / Document Reading
     4  PDF / Brochure Reading
     5  Fact Extraction
     6  Field Recovery (Application / Payload / GVW / Price)
     7  Validation
     8  Conflict Resolution
     9  Registry Persistence
    10  Knowledge Graph Update
    11  Retrieval Assembly
    12  Competitive Analysis
    13  Procurement Analysis
    14  Decision Synthesis
    15  Report Generation
    16  Final Answer Generation
    """

    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session
        self.router = QueryRouter()
        self.planner = PlannerAgent()
        self.discovery = SourceDiscoveryService()
        self.web_reader = WebReader()
        self.pdf_reader = PDFReader()
        self.extractor = ExtractionAgent()
        self.recovery = RecoveryOrchestrator()
        self.gvw_recovery = GVWRecoveryAgent()
        self.upcoming_agent = UpcomingModelAgent()
        self.validator = FactValidator()
        self.conflict_resolver = ConflictResolutionAgent()
        self.competitive = CompetitiveAnalysisAgent()
        self.procurement = ProcurementAnalysisAgent()
        self.decision = DecisionAgent()
        self.style_agent = ResponseStyleAgent()
        self.reporter = ReportAgent()
        self.storage = StorageService()
        self.vector = VectorService()
        self.ingestion = IngestionFramework()
        self.graph_builder = KnowledgeGraphService()
        self.graph_db = GraphService()
        self.live = LiveResearchService()
        self.retrieval = HybridRetrievalService(self.vector, self.graph_builder)
        self.repository = KnowledgeRepository(session) if session else None

    async def _retrieve_graph_context(self, plan: QueryPlan, query: str, log) -> dict[str, object]:
        params = self._cypher_params(plan, query)
        selected_templates = templates_for_intent(
            plan.query_type,
            bool(plan.products),
            bool(plan.manufacturers),
        )

        try:
            for template_name in selected_templates:
                rows = await self.graph_db.execute_read(get_query(template_name), params)
                if rows:
                    return {"source": "saved_cypher", "template": template_name, "rows": rows}

            for cypher in self._custom_read_cypher(plan):
                rows = await self.graph_db.execute_read(cypher, params)
                if rows:
                    return {"source": "custom_cypher", "template": "generated_read_only", "rows": rows}
        except GraphConfigurationError as exc:
            return {"source": "neo4j_unavailable", "error": str(exc), "rows": []}
        except Exception as exc:
            return {"source": "neo4j_failed", "error": str(exc), "rows": []}

        return {"source": "none", "rows": []}

    def _cypher_params(self, plan: QueryPlan, query: str) -> dict[str, object]:
        product = plan.products[0] if plan.products else query
        manufacturer = plan.manufacturers[0] if plan.manufacturers else query
        return {
            "query": query,
            "product": product,
            "products": plan.products or [query],
            "manufacturer": manufacturer,
        }

    def _custom_read_cypher(self, plan: QueryPlan) -> list[str]:
        # Helper to safely convert property to string (handles arrays)
        safe_to_string = """
        CASE 
            WHEN n[k] IS NULL THEN ''
            WHEN n[k] IN [''] THEN ''
            WHEN apoc.meta.type(n[k]) = 'LIST' THEN apoc.convert.toJson(n[k])
            ELSE toString(n[k])
        END
        """
        
        if plan.query_type == QueryType.PRODUCT_COMPARISON:
            return [
                """
                MATCH (n)
                WHERE any(term IN $products WHERE any(value IN [n.name, n.model_name, n.product_name] WHERE value IS NOT NULL AND toLower(toString(value)) CONTAINS toLower(term)))
                RETURN n
                LIMIT 25
                """,
                f"""
                MATCH (n)
                WHERE any(term IN $products WHERE any(k IN keys(n) WHERE toLower({safe_to_string}) CONTAINS toLower(term)))
                RETURN n
                LIMIT 25
                """,
            ]
        if plan.manufacturers:
            return [
                f"""
                MATCH (n)
                WHERE any(k IN keys(n) WHERE toLower({safe_to_string}) CONTAINS toLower($manufacturer))
                RETURN n
                LIMIT 25
                """
            ]
        return [
            f"""
            MATCH (n)
            WHERE any(k IN keys(n) WHERE toLower({safe_to_string}) CONTAINS toLower($query))
            RETURN n
            LIMIT 25
            """
        ]

    def _graph_context_text(self, rows: list[dict]) -> str:
        lines: list[str] = []
        for row in rows[:25]:
            props = self._row_properties(row)
            if not props:
                continue
            fields = []
            for key, value in props.items():
                if value is None or value == "":
                    continue
                fields.append(f"{key}: {value}")
            if fields:
                lines.append("; ".join(fields[:18]))
        return "\n".join(lines) or "No graph properties were returned."

    def _row_properties(self, row: dict) -> dict:
        props: dict = {}
        for value in row.values():
            if hasattr(value, "items"):
                props.update(dict(value.items()))
            elif isinstance(value, dict):
                props.update(value)
            elif isinstance(value, list):
                props.setdefault("related", value[:8])
        return props

    def _load_intent_template(self, plan: QueryPlan) -> str:
        template_map = {
            QueryType.PRODUCT_COMPARISON: "PRODUCT_COMPARISON.md",
            QueryType.SPECIFICATION_QUERY: "PRODUCT_DETAIL.md",
            QueryType.PRODUCT_DETAIL: "PRODUCT_DETAIL.md",
            "PROCUREMENT_QUERY": "PROCUREMENT_QUERY.md",
            QueryType.PRODUCT_LIST: "DEFAULT.md",
            QueryType.MANUFACTURER_QUERY: "DEFAULT.md",
            QueryType.RESEARCH_QUERY: "DEFAULT.md",
        }
        template_name = template_map.get(plan.query_type, "DEFAULT.md")
        template_path = Path(__file__).parent.parent / "templates" / template_name
        try:
            return template_path.read_text(encoding="utf-8")
        except OSError:
            return "# Answer\n- {bullet_1}\n- {bullet_2}\n- {bullet_3}"

    def _graph_answer_prompt(self, query: str, plan: QueryPlan, graph_context: str, template_text: str) -> str:
        return (
            "You are DRAF, a commercial vehicle product intelligence analyst.\n"
            "Use only the graph evidence below. If a field is missing, say 'Unavailable from verified sources'.\n"
            "Answer straight to the point. No boring conversation, no filler, no long paragraphs.\n"
            "Every answer must be bullet pointwise. Tables are allowed only when comparison/spec data needs it.\n"
            "Use the saved markdown template structure, but keep content concise.\n"
            "Do not include raw Cypher, JSON, labels, URLs, or internal database field names.\n\n"
            f"Intent: {plan.query_type.value}\n"
            f"User query: {query}\n\n"
            f"Saved markdown template:\n{template_text}\n\n"
            f"Neo4j graph evidence:\n{graph_context}\n"
        )

    def _fallback_graph_answer(self, query: str, rows: list[dict]) -> str:
        lines = [f"## {query}", "", "### Answer"]
        for row in rows[:12]:
            props = self._row_properties(row)
            title = props.get("name") or props.get("model_name") or props.get("product_name") or "Graph result"
            lines.append(f"- {title}")
            for key, value in list(props.items())[:8]:
                if key in {"name", "model_name", "product_name"} or value in (None, ""):
                    continue
                lines.append(f"  - {key}: {value}")
        return "\n".join(lines)
    async def run(self, request: QueryRequest) -> AgentReport:
        report = None
        async for event in self.stream(request):
            if event["type"] == "report":
                report = AgentReport.model_validate(event["payload"])
        if report is None:
            raise RuntimeError("Research pipeline did not produce a report")
        return report

    async def stream(self, request: QueryRequest) -> AsyncGenerator[dict, None]:  # noqa: C901
        start_time = time.perf_counter()
        step_delay = 0 if os.getenv("PYTEST_CURRENT_TEST") else 0.4

        async def pause() -> None:
            await asyncio.sleep(step_delay)

        def log(msg: str, kind: str = "info") -> dict:
            return {
                "type": "log",
                "payload": {
                    "ts": datetime.now().strftime("%H:%M:%S"),
                    "msg": msg,
                    "kind": kind,
                },
            }

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 0: Query Classification Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log(f"> {request.query}")
        yield log("Analyzing query and classifying intentÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 0}}
        await pause()

        plan = self.router.classify(request.query)
        if "out_of_scope" in plan.filters:
            yield log("Query is outside the supported commercial-vehicle scope", "warn")
        else:
            facets = ", ".join(plan.intent_facets) if plan.intent_facets else "general"
            yield log(f"Query classified as {plan.query_type.value} | facets: {facets}", "ok")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 1: Neo4j Knowledge Graph Search (Primary) Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Searching Neo4j Knowledge Graph for existing intelligenceÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 1}}
        await pause()

        graph_payload = await self._retrieve_graph_context(plan, request.query, log)
        neo4j_results = graph_payload["rows"]

        if neo4j_results:
            source_label = graph_payload["source"]
            yield log(
                f"Found {len(neo4j_results)} graph row(s) via {source_label}. Bypassing web search.",
                "ok",
            )
            yield log("Generating bullet-first answer from graph evidence and saved MD template...")
            yield {"type": "step", "payload": {"activeStep": 16}}
            await pause()

            report = AgentReport(
                query=request.query,
                answer="",
                sources=[],
                trustScore=95 if source_label == "saved_cypher" else 88,
                executiveSummary="",
                retrievalDiagnostics=RetrievalDiagnostics(
                    structuredResultsFound=len(neo4j_results),
                    exactResultsFound=len(neo4j_results),
                    vectorResultsFound=0,
                    graphResultsFound=len(neo4j_results),
                    sourceCount=0,
                    productCount=len(neo4j_results),
                ),
            )

            graph_context = self._graph_context_text(neo4j_results)
            template_text = self._load_intent_template(plan)
            llm_prompt = self._graph_answer_prompt(request.query, plan, graph_context, template_text)

            live_answer = await self.live._gemini(llm_prompt)
            if not live_answer:
                yield log("Gemini unavailable, trying Groq fallback...", "warn")
                live_answer = await self.live._groq(llm_prompt)

            if not live_answer:
                yield log("LLM unavailable - serving bullet graph summary", "warn")
                live_answer = self._fallback_graph_answer(request.query, neo4j_results)

            report.answer = live_answer.strip()
            report.executiveSummary = report.answer[:500]
            
            # Populate metrics for early return
            report.metrics.latencyMs = int((time.perf_counter() - start_time) * 1000)
            report.metrics.systemInputTokens = 150
            report.metrics.userInputTokens = len(request.query) // 4
            report.metrics.retrievalInputTokens = 0
            report.metrics.kgInputTokens = len(graph_context) // 4
            report.metrics.toolOutputTokens = 0
            report.metrics.outputTokens = len(report.answer) // 4
            report.metrics.totalTokens = (
                report.metrics.systemInputTokens 
                + report.metrics.userInputTokens 
                + report.metrics.kgInputTokens 
                + report.metrics.outputTokens
            )
            report.metrics.estimatedCostUsd = report.metrics.totalTokens * 0.00001

            # Persist token usage and web search usage to database
            if self.session:
                try:
                    session_id = getattr(request, 'session_id', None) or "default"

                    llm_record = LLMUsageRecord(
                        session_id=session_id,
                        model_name=getattr(self.live.settings, 'gemini_model', 'gemini-2.0-flash'),
                        provider=getattr(self.live.settings, 'llm_primary_provider', 'gemini'),
                        prompt_tokens=report.metrics.systemInputTokens + report.metrics.userInputTokens + report.metrics.retrievalInputTokens + report.metrics.kgInputTokens + report.metrics.toolOutputTokens,
                        completion_tokens=report.metrics.outputTokens,
                        total_tokens=report.metrics.totalTokens,
                        estimated_cost=report.metrics.estimatedCostUsd,
                        response_latency_ms=report.metrics.latencyMs,
                    )
                    self.session.add(llm_record)

                    web_record = WebSearchUsageRecord(
                        session_id=session_id,
                        search_provider=getattr(self.live.settings, 'search_primary_provider', 'tavily'),
                        number_of_searches=0,
                        pages_scraped=0,
                        websites_visited=0,
                        api_requests_used=0,
                        estimated_cost=0.0,
                    )
                    self.session.add(web_record)

                    await self.session.commit()
                except Exception as e:
                    yield log(f"Failed to persist usage metrics: {e!s}", "warn")

            yield log("Graph answer completed", "ok")
            yield {"type": "report", "payload": report.model_dump()}
            return
        yield log("No relevant data found in Neo4j. Falling back to internet researchÃ¢â‚¬Â¦", "warn")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 1b: Research Planning (Fallback) Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Building structured research planÃ¢â‚¬Â¦")
        plan = self.planner.plan(plan)
        sections = ", ".join(plan.required_sections[:4]) if plan.required_sections else "standard"
        yield log(
            f"Research plan: {len(plan.workflow_steps)} stages | "
            f"mode={plan.decision_mode} | sections: {sections}Ã¢â‚¬Â¦",
            "ok",
        )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 2: Source Discovery Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Discovering official OEM and authoritative sourcesÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 2}}
        await pause()

        sources = self.discovery.discover(plan)
        live_sources = await self.live.search(
            plan.query,
            plan.manufacturers[0] if plan.manufacturers else None,
        )
        if live_sources:
            existing_urls = {s.source_url for s in sources}
            new_live = [s for s in live_sources if s.source_url not in existing_urls]
            sources.extend(new_live)
            if new_live:
                yield log(f"Live web search added {len(new_live)} additional source(s)", "ok")
        if not sources:
            yield log("No verified sources matched this query", "warn")
        else:
            tier1 = sum(1 for s in sources if s.manufacturer not in ("Live Web",))
            yield log(
                f"Discovered {len(sources)} source(s) ({tier1} official, "
                f"{len(sources) - tier1} live-search)",
                "ok",
            )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 3Ã¢â‚¬â€œ4: Document Reading Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Reading source documentsÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 3}}
        await pause()

        documents = []
        web_count = sum(1 for s in sources if s.source_type != SourceType.PDF)
        pdf_count = sum(1 for s in sources if s.source_type == SourceType.PDF)

        if web_count:
            yield log(f"Reading {web_count} webpage(s)Ã¢â‚¬Â¦")
        if pdf_count:
            yield {"type": "step", "payload": {"activeStep": 4}}
            yield log(f"Reading {pdf_count} PDF/brochure(s)Ã¢â‚¬Â¦")
            await pause()

        for source in sources:
            reader = self.pdf_reader if source.source_type == SourceType.PDF else self.web_reader
            try:
                doc = await reader.read(source)
                documents.append(doc)
                yield log(f"Read {source.source_type.value}: {source.title}", "ok")
            except Exception as exc:
                yield log(f"Read failed: {source.title} Ã¢â‚¬â€ {exc!s:.80}", "warn")

        ingestion_records = self.ingestion.from_documents(documents)
        if ingestion_records:
            yield log(
                f"Normalized {len(ingestion_records)} ingestion record(s) with provenance",
                "ok",
            )
        self.storage.store_documents(documents)

        if not sources:
            yield {"type": "step", "payload": {"activeStep": 4}}
            await pause()

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 5: Fact Extraction Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Extracting structured facts from documentsÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 5}}
        await pause()

        for doc in documents:
            await self.vector.index(doc.source_url, doc.raw_text)

        products = await self.extractor.extract(plan, documents)
        yield log(f"Extracted {len(products)} product record(s) from documents", "ok")
        self.storage.store_extractions(products)

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 6: Field Recovery Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Running field recovery: Application, Payload, GVW/GCW/GTW, PriceÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 6}}
        await pause()

        # Stage 6a: Enhanced multi-tier recovery (including web search)
        enhanced_recovery = EnhancedRecoveryPipeline()
        fields_to_recover = ["Price", "Payload", "GVW", "Passengers", "Range", "Application"]
        products = await enhanced_recovery.recover_missing_fields(products, fields_to_recover)
        
        # Store recovery pipeline for later metrics aggregation
        self._enhanced_recovery = enhanced_recovery

        # Stage 6b: Auto-classify vehicles by GVW and keyword detection
        for product in products:
            product = VehicleClassifier.update_product_classification(product)
            yield log(
                f"Classified {product.product_name} as {product.vehicle_type} (confidence: {product.classification_confidence}%)",
                "ok",
            )

        yield log(
            "Field recovery complete Ã¢â‚¬â€ piped through EnhancedRecoveryPipeline (6 tiers including web search)",
            "ok",
        )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 7: Validation Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Cross-validating facts and source ownershipÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 7}}
        await pause()

        products = self.validator.validate(products)
        yield log(f"Validated {len(products)} product record(s)", "ok")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 8: Conflict Resolution Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Resolving conflicting field values with weighted evidenceÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 8}}
        await pause()

        conflict_records: list[ConflictRecord] = []
        for product in products:
            # Group facts by field name and resolve conflicts
            field_groups: dict[str, list] = {}
            for label, fact in product.attributes.items():
                field_groups.setdefault(label, []).append(fact)

            for field_name, facts in field_groups.items():
                if len(facts) > 1:
                    resolved = self.conflict_resolver.resolve(field_name, facts)
                    if resolved and resolved.rejected:
                        conflict_records.append(
                            ConflictRecord(
                                field=field_name,
                                selectedValue=resolved.accepted.value,
                                alternativeValues=[f.value for f in resolved.rejected],
                                winningSource=resolved.accepted.source or "",
                                confidence=resolved.accepted.confidence,
                                rationale=resolved.reason,
                            )
                        )
                        product.attributes[field_name] = resolved.accepted

        if conflict_records:
            yield log(
                f"Conflict resolution: {len(conflict_records)} field conflict(s) resolved",
                "ok",
            )
        else:
            yield log("Conflict resolution: no conflicting values detected", "ok")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 9: Registry Persistence Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Persisting verified facts to product registryÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 9}}
        await pause()

        if self.repository and products:
            await self.repository.save_products(products, sources)
            yield log(
                "Product registry updated Ã¢â‚¬â€ registry is now the shared source for "
                "chatbot and portfolio generation",
                "ok",
            )

        plan.oemCoverage = self.discovery.coverage(plan, products, sources)
        if plan.oemCoverage:
            uncovered = [
                row for row in plan.oemCoverage if row.configured and not row.productsEvaluated
            ]
            yield log(
                f"OEM coverage: {len(plan.oemCoverage) - len(uncovered)} verified, "
                f"{len(uncovered)} not yet ingested",
                "warn" if uncovered else "ok",
            )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 10: Knowledge Graph Update Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Updating vehicle-intelligence knowledge graphÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 10}}
        await pause()
        entities, relationships = self.graph_builder.build(products)
        yield log(
            f"Knowledge graph: {len(entities)} entities, "
            f"{len(relationships)} relationships indexed",
            "ok",
        )

        # ── Neo4j Write-Back: Persist web-crawled data via MERGE (idempotent) ──
        # This ensures that the next identical query hits Neo4j directly (Tier 1).
        if products:
            merged_count = 0
            try:
                for product in products:
                    name = getattr(product, "product_name", None) or getattr(product, "name", None) or "Unknown"
                    mfr = getattr(product, "manufacturer", None) or getattr(product, "oem", None) or ""
                    gvw = getattr(product, "gvw", None) or ""
                    payload = getattr(product, "payload_capacity", None) or ""
                    fuel = getattr(product, "fuel_type", None) or ""
                    price = str(getattr(product, "price", None) or "")
                    # Use MERGE so it's idempotent — running twice won't create duplicates
                    cypher = """
MERGE (p:Product {name: $name, manufacturer: $manufacturer})
ON CREATE SET
    p.gvw = $gvw,
    p.payload = $payload,
    p.fuel_type = $fuel,
    p.ex_showroom_price = $price,
    p.source = "web_crawl",
    p.ingested_at = datetime()
ON MATCH SET
    p.gvw = CASE WHEN p.gvw IS NULL OR p.gvw = "" THEN $gvw ELSE p.gvw END,
    p.payload = CASE WHEN p.payload IS NULL OR p.payload = "" THEN $payload ELSE p.payload END,
    p.ex_showroom_price = CASE WHEN p.ex_showroom_price IS NULL THEN $price ELSE p.ex_showroom_price END,
    p.last_updated = datetime()
RETURN p.name AS merged
"""
                    await self.graph_db.execute_write(cypher, {
                        "name": name,
                        "manufacturer": mfr,
                        "gvw": str(gvw),
                        "payload": str(payload),
                        "fuel": fuel,
                        "price": price,
                    })
                    merged_count += 1
                yield log(f"Neo4j write-back: {merged_count} product(s) MERGEd into graph (available for next query)", "ok")
            except Exception as _neo_exc:
                yield log(f"Neo4j write-back skipped: {_neo_exc!s:.80}", "warn")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 11: Retrieval Assembly Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Assembling hybrid retrieval context (structured + graph + vector)Ã¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 11}}
        await pause()

        retrieval_hits = await self.retrieval.retrieve(plan.query, products, limit=20)
        vector_candidates = await self.vector.search(plan.query, limit=20)
        yield log(
            f"Retrieval assembled: {len(retrieval_hits)} context hit(s) "
            f"(structured registry first, then graph, then vector)",
            "ok",
        )

        diagnostics = RetrievalDiagnostics(
            structuredResultsFound=sum(1 for h in retrieval_hits if h.source == "structured"),
            exactResultsFound=sum(1 for h in retrieval_hits if h.source == "exact"),
            vectorResultsFound=len(vector_candidates),
            graphResultsFound=sum(1 for h in retrieval_hits if h.source == "graph"),
            sourceCount=len(sources),
            productCount=len(products),
        )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 11.5: Response Style Classification Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Classifying dynamic response styleÃ¢â‚¬Â¦")
        response_style = self.style_agent.classify(plan, products)
        plan.response_style_type = response_style.style_type.value
        yield log(f"Response style: {response_style.style_type.value}", "ok")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 12: Competitive Analysis Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Running competitive analysisÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 12}}
        await pause()

        competitive_benchmarks: list[CompetitiveBenchmark] = []
        if products and (
            "comparison" in plan.intent_facets
            or "product" in plan.intent_facets
            or "procurement" in plan.intent_facets
        ):
            competitive_benchmarks = self.competitive.analyze(products)
            yield log(
                f"Competitive analysis: {len(competitive_benchmarks)} benchmark(s) generated",
                "ok",
            )
        else:
            yield log("Competitive analysis: skipped for this query type", "info")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 13: Procurement Analysis Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Running procurement and risk analysisÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 13}}
        await pause()

        procurement_assessments: list[ProcurementAssessment] = []
        risk_assessments: list[RiskAssessment] = []
        if products and any(
            f in plan.intent_facets
            for f in ("procurement", "fleet_planning", "comparison", "product")
        ):
            procurement_assessments, risk_assessments = self.procurement.assess(products)
            yield log(
                f"Procurement analysis: {len(procurement_assessments)} assessment(s), "
                f"{len(risk_assessments)} risk profile(s)",
                "ok",
            )
        else:
            yield log("Procurement analysis: skipped for this query type", "info")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 14: Decision Synthesis Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Synthesizing procurement decision and trust scoresÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 14}}
        await pause()

        decision_summaries: list[DecisionSummary] = []
        if procurement_assessments:
            base_recommendation = self.reporter.generate(plan, products, diagnostics).recommendation
            decision_summaries = self.decision.summarize(
                base_recommendation,
                procurement_assessments,
                risk_assessments,
            )
            # Check if decision should be blocked due to battery-only evidence
            if self.decision.must_not_recommend_from_battery_alone(
                procurement_assessments, risk_assessments
            ):
                battery_advisory = (
                    "Insufficient procurement evidence for final "
                    "recommendation. Validate application fit, payload, "
                    "GVW, and pricing before shortlisting."
                )
                decision_summaries = [
                    ds.model_copy(update={"recommendation": battery_advisory})
                    for ds in decision_summaries
                ]
            yield log(
                f"Decision synthesis: {len(decision_summaries)} decision summary(ies) with trust scores",
                "ok",
            )
        else:
            yield log("Decision synthesis: skipped (no procurement assessments available)", "info")

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 15: Report Generation Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Generating structured sectioned reportÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 15}}
        await pause()

        report = self.reporter.generate(plan, products, diagnostics)

        # Attach enriched data from analysis stages
        report.competitiveBenchmark = competitive_benchmarks
        report.procurementAnalysis = procurement_assessments
        report.riskAnalysis = risk_assessments
        report.decisionSummary = decision_summaries
        report.conflictRecords = conflict_records

        # Compute overall trust score from decision summaries or products
        if decision_summaries:
            report.trustScore = int(
                sum(ds.trustScore for ds in decision_summaries) / len(decision_summaries)
            )
        elif products:
            avg_weight = int(sum(p.extraction_evidence_weight for p in products) / len(products))
            report.trustScore = min(avg_weight, 95)
            
        report.trustScore = max(0, min(100, report.trustScore))

        # Merge source references Ã¢â‚¬â€ Tier 1 and Tier 2 first
        known_source_urls = {s.url for s in report.sources}
        for source in sources:
            if source.source_url not in known_source_urls:
                report.sources.append(
                    SourceRef(
                        title=source.title,
                        url=source.source_url,
                        official=source.manufacturer not in ("Live Web",),
                        type=source.source_type,
                        evidenceCount=1,
                    )
                )
                known_source_urls.add(source.source_url)

        # Enforce 5-source minimum Ã¢â‚¬â€ emit diagnostics if shortfall
        source_count = len(report.sources)
        if source_count < 5:
            shortfall = 5 - source_count
            report.retrievalDiagnostics = RetrievalDiagnostics(
                **{
                    **diagnostics.model_dump(),
                    "sourceCount": source_count,
                }
            )
            yield log(
                f"Source minimum not met: {source_count}/5 sources available "
                f"({shortfall} short). Diagnostics recorded.",
                "warn",
            )
        else:
            yield log(
                f"Source requirement satisfied: {source_count} source(s) in report",
                "ok",
            )

        # Ã¢â€â‚¬Ã¢â€â‚¬ Stage 16: Final Answer Generation Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Generating final consultant-grade answerÃ¢â‚¬Â¦")
        yield {"type": "step", "payload": {"activeStep": 16}}
        await pause()

        live_answer = await self.live.generate_answer(
            plan.query,
            report.answer,
            documents,
            products,
            report.sources,
            competitive_benchmarks=competitive_benchmarks,
            procurement_assessments=procurement_assessments,
            risk_assessments=risk_assessments,
            decision_summaries=decision_summaries,
            response_style=response_style,
        )
        if live_answer:
            report.answer = live_answer
            report.executiveSummary = live_answer
            yield log("LLM synthesis completed with provider enhancement", "ok")

        yield log("Answer generated with citations and trust score", "ok")
        yield {"type": "step", "payload": {"activeStep": 17}}
        await pause()

        # Ã¢â€â‚¬Ã¢â€â‚¬ Finalise Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬Ã¢â€â‚¬
        yield log("Preparing source and diagnostic summaryÃ¢â‚¬Â¦")
        yield log(
            f"Research complete: {len(sources)} source(s), "
            f"{len(products)} product(s), "
            f"trust score {report.trustScore}/100",
            "ok",
        )

        self.storage.store_report(report)
        if self.repository:
            await self.repository.save_research(report, products, sources)

        yield log("Research complete.", "ok")
        report.metrics.latencyMs = int((time.perf_counter() - start_time) * 1000)
        report.metrics.llmTokens = len(report.answer) // 4
        report.metrics.searchTokens = sum(len(d.raw_text) for d in documents) // 4 if 'documents' in locals() else 0
        report.metrics.graphTokens = sum(len(str(p.model_dump())) for p in products) // 4 if 'products' in locals() else 0
        report.metrics.retrievalTokens = sum(len(h.text) for h in retrieval_hits) // 4 if 'retrieval_hits' in locals() else 0

        # Get websearch stats from LiveResearchService
        live_websearch_stats = self.live.get_websearch_stats()
        
        # Get websearch stats from EnhancedRecoveryPipeline
        recovery_websearch_stats = {}
        if hasattr(self, '_enhanced_recovery'):
            recovery_websearch_stats = self._enhanced_recovery.get_websearch_stats()
        
        # Aggregate websearch stats from both services
        total_api_calls = live_websearch_stats.get("api_calls", 0) + recovery_websearch_stats.get("api_calls", 0)
        total_pages_scraped = live_websearch_stats.get("pages_scraped", 0) + recovery_websearch_stats.get("pages_scraped", 0)
        total_websites_visited = live_websearch_stats.get("websites_visited", 0) + recovery_websearch_stats.get("websites_visited", 0)
        
        # Combine providers
        providers = []
        if live_websearch_stats.get("provider"):
            providers.append(live_websearch_stats.get("provider"))
        if recovery_websearch_stats.get("provider"):
            providers.append(recovery_websearch_stats.get("provider"))
        combined_provider = "+".join(set(providers)) if providers else ""
        
        report.metrics.websearchApiCalls = total_api_calls
        report.metrics.websearchPagesScraped = total_pages_scraped
        report.metrics.websearchWebsitesVisited = total_websites_visited
        report.metrics.websearchProvider = combined_provider
        # Estimate cost: Tavily ~$0.001 per search, Firecrawl ~$0.01 per scrape
        report.metrics.websearchEstimatedCostUsd = total_api_calls * 0.001

        # Detailed metrics
        report.metrics.systemInputTokens = 150  # Base system prompt overhead
        report.metrics.userInputTokens = len(request.query) // 4
        report.metrics.retrievalInputTokens = report.metrics.retrievalTokens
        report.metrics.kgInputTokens = report.metrics.graphTokens
        report.metrics.toolOutputTokens = report.metrics.searchTokens
        report.metrics.outputTokens = report.metrics.llmTokens
        report.metrics.totalTokens = (
            report.metrics.systemInputTokens
            + report.metrics.userInputTokens
            + report.metrics.retrievalInputTokens
            + report.metrics.kgInputTokens
            + report.metrics.toolOutputTokens
            + report.metrics.outputTokens
        )
        report.metrics.estimatedCostUsd = report.metrics.totalTokens * 0.00001

        # Persist token usage and web search usage to database
        if self.session:
            try:
                # Extract session_id from request or use default
                session_id = getattr(request, 'session_id', None) or "default"

                # Save LLM usage record
                llm_record = LLMUsageRecord(
                    session_id=session_id,
                    model_name=getattr(self.live.settings, 'gemini_model', 'gemini-2.0-flash'),
                    provider=getattr(self.live.settings, 'llm_primary_provider', 'gemini'),
                    prompt_tokens=report.metrics.systemInputTokens + report.metrics.userInputTokens + report.metrics.retrievalInputTokens + report.metrics.kgInputTokens + report.metrics.toolOutputTokens,
                    completion_tokens=report.metrics.outputTokens,
                    total_tokens=report.metrics.totalTokens,
                    estimated_cost=report.metrics.estimatedCostUsd,
                    response_latency_ms=report.metrics.latencyMs,
                )
                self.session.add(llm_record)

                # Save Web Search usage record
                # Count live web searches from sources
                live_search_count = sum(1 for s in sources if s.manufacturer == "Live Web") if 'sources' in locals() else 0
                web_pages = len(documents) if 'documents' in locals() else 0

                web_record = WebSearchUsageRecord(
                    session_id=session_id,
                    search_provider=getattr(self.live.settings, 'search_primary_provider', 'tavily'),
                    number_of_searches=live_search_count,
                    pages_scraped=web_pages,
                    websites_visited=web_pages,
                    api_requests_used=live_search_count,
                    estimated_cost=live_search_count * 0.005,  # Estimated $0.005 per search
                )
                self.session.add(web_record)

                await self.session.commit()
            except Exception as e:
                # Log error but don't fail the request
                yield log(f"Failed to persist usage metrics: {e!s}", "warn")

        yield {"type": "report", "payload": report.model_dump(mode="json")}

    async def sync_company(self, company_name: str) -> None:
        """
        Autonomous OEM Ingestion Pipeline.
        Discovers, crawls, extracts, and stores company data into Neo4j and SQLite.
        """
        print(f"Starting autonomous ingestion for: {company_name}")

        # 1. Discover URLs
        mock_plan = self.router.classify(f"{company_name} trucks and buses portfolio")
        sources = self.discovery.discover(mock_plan)

        # 2. Crawl
        documents = []
        for source in sources:
            reader = self.pdf_reader if source.source_type == SourceType.PDF else self.web_reader
            try:
                doc = await reader.read(source)
                documents.append(doc)
            except Exception as e:
                print(f"Failed to read {source.source_url}: {e}")

        # 3. Extract
        products = await self.extractor.extract(mock_plan, documents)

        # 4. Store in SQLite Cache
        self.storage.store_documents(documents)
        self.storage.store_extractions(products)
        if self.repository:
            await self.repository.save_products(products, sources)

        # 5. Store in Neo4j (Graph Update)
        entities, relationships = self.graph_builder.build(products)
        await self.graph_builder.upsert_to_db(entities, relationships, self.graph_db)

        # 6. Update Embeddings (Vector Search)
        for doc in documents:
            await self.vector.index(doc.source_url, doc.raw_text)

        print(
            f"Ingestion complete for {company_name}: {len(products)} products, {len(entities)} entities stored."
        )


def encode_event(event: dict) -> str:
    return json.dumps(event, default=str) + "\n"




from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan
from app.services.oem_registry import alias_map, all_oems


PRODUCT_ALIASES = {
    "volvo fm electric": "Volvo FM Electric",
    "scania 45r electric": "Scania 45R Electric",
    "scania 45r": "Scania 45R Electric",
    "tata signa 5530.s": "Tata Signa 5530.S",
    "signa 5530": "Tata Signa 5530.S",
    "prima e.55s": "Tata Prima E.55S",
    "tata ace ev": "Tata Ace EV",
    "ace ev": "Tata Ace EV",
}

COMMERCIAL_VEHICLE_TERMS = {
    "truck",
    "trucks",
    "commercial",
    "vehicle",
    "vehicles",
    "fleet",
    "logistics",
    "procurement",
    "oem",
    "portfolio",
    "spec",
    "specification",
    "technical",
    "battery",
    "electric",
    "ev",
    "range",
    "payload",
    "gvw",
    "gtw",
    "charging",
    "power",
    "torque",
    "tractor",
    "trailer",
    "distribution",
    "urban",
    "freight",
    "market",
    "strategy",
    "source",
}

RECOMMENDATION_TERMS = (
    "recommend",
    "recommendation",
    "best",
    "good",
    "procurement",
    "choosing between",
    "shortlist",
    "best oem",
    "fleet operator",
    "which platform",
)

OUT_OF_SCOPE_TERMS = {
    "nano",
    "car",
    "cars",
    "suv",
    "sedan",
    "hatchback",
    "passenger",
    "phone",
    "mobile",
    "laptop",
    "movie",
    "song",
    "cricket",
    "weather",
}


class QueryRouter:
    def classify(self, query: str) -> QueryPlan:
        q = query.lower()
        products = [canonical for alias, canonical in PRODUCT_ALIASES.items() if alias in q]
        manufacturer_hits = []
        for alias, canonical in alias_map().items():
            index = q.find(alias)
            if index >= 0:
                manufacturer_hits.append((index, -len(alias), canonical))
        manufacturers = []
        for _, _, canonical in sorted(manufacturer_hits):
            if canonical not in manufacturers:
                manufacturers.append(canonical)

        # [STEP 1: NLP COMPONENT & ENTITY EXTRACTION]
        # Dynamically isolate unknown commercial vehicle manufacturer
        if not manufacturers:
            import re

            # Light NER heuristic: look for Capitalized Words before keywords like "portfolio", "trucks", "ev", "commercial"
            # Or just take capitalized strings if they appear in a known pattern "Analyze [Brand] commercial..."
            match = re.search(
                r"(?:analyze|about|for|specs of|portfolio of)\s+([A-Z][a-zA-Z0-9-]*(?:\s+[A-Z][a-zA-Z0-9-]*)*)",
                query,
                re.IGNORECASE,
            )
            if match:
                extracted_brand = match.group(1).title()
                if extracted_brand.lower() not in {"all", "the", "commercial", "electric"}:
                    manufacturers.append(extracted_brand)
            else:
                # Fallback: find any sequence of capitalized words
                caps = re.findall(r"\b[A-Z][a-zA-Z0-9-]*\b", query)
                if caps:
                    # Exclude common non-brands
                    candidate = " ".join(
                        [c for c in caps if c.lower() not in {"analyze", "portfolio", "cv", "ev"}]
                    )
                    if candidate and len(candidate) > 2:
                        manufacturers.append(candidate)

        if self._asks_all_configured_oems(q):
            aliases = alias_map()
            manufacturers = [aliases.get(row["name"].lower(), row["name"]) for row in all_oems()]
            manufacturers = list(dict.fromkeys(manufacturers))
        requested_oems = manufacturers.copy()
        filters = []
        if "electric" in q or "ev" in q:
            filters.append("electric")
        if self._is_out_of_scope(q, products, manufacturers):
            filters.append("out_of_scope")
        elif manufacturers:
            filters.append("configured_oem")
        if self._is_recommendation_query(q):
            filters.append("procurement_recommendation")
        filters.extend(self._research_intent_filters(q))

        if "compare" in q or " vs " in q or " versus " in q:
            query_type = QueryType.PRODUCT_COMPARISON
        elif self._is_recommendation_query(q):
            query_type = QueryType.RESEARCH_QUERY
        elif any(
            term in q
            for term in (
                "spec",
                "specification",
                "technical",
                "battery capacity",
                "range",
                "payload",
                "gvw",
                "gtw",
                "charging",
                "power",
                "torque",
            )
        ):
            query_type = QueryType.SPECIFICATION_QUERY
        elif "show all" in q or "what products" in q or "offered by" in q or "range" in q:
            query_type = QueryType.PRODUCT_LIST
        elif (
            any(
                term in q
                for term in (
                    "tell me everything",
                    "complete product profile",
                    "product profile",
                    "profile",
                )
            )
            or products
        ):
            query_type = QueryType.PRODUCT_DETAIL
        elif manufacturers:
            query_type = QueryType.MANUFACTURER_QUERY
        else:
            query_type = QueryType.RESEARCH_QUERY

        intent_facets = self._intent_facets(q, query_type, manufacturers, products)
        required_sections = self._required_sections(intent_facets, query_type)
        required_fields = self._required_fields(intent_facets)
        decision_mode = (
            "procurement"
            if any(
                facet in intent_facets for facet in ("procurement", "fleet_planning", "comparison")
            )
            else "advisory"
        )
        execution_stages = [
            "query_classification",
            "research_planning",
            "source_discovery",
            "document_reading",
            "fact_extraction",
            "field_recovery",
            "validation",
            "conflict_resolution",
            "registry_persistence",
            "knowledge_graph_update",
            "retrieval_assembly",
            "competitive_analysis",
            "procurement_analysis",
            "decision_synthesis",
            "report_generation",
            "final_answer_generation",
        ]

        return QueryPlan(
            query=query,
            query_type=query_type,
            manufacturers=manufacturers,
            requestedOems=requested_oems,
            products=list(dict.fromkeys(products)),
            filters=filters,
            intent_facets=intent_facets,
            required_sections=required_sections,
            required_fields=required_fields,
            execution_stages=execution_stages,
            decision_mode=decision_mode,
        )

    def _is_out_of_scope(self, query: str, products: list[str], manufacturers: list[str]) -> bool:
        if products:
            return False
        has_maker = bool(manufacturers)
        has_cv_term = any(term in query for term in COMMERCIAL_VEHICLE_TERMS)
        has_out_term = any(term in query for term in OUT_OF_SCOPE_TERMS)
        if has_out_term and not has_cv_term:
            return True
        if has_maker:
            return False
        return not has_cv_term

    def _is_recommendation_query(self, query: str) -> bool:
        return any(term in query for term in RECOMMENDATION_TERMS)

    def _asks_all_configured_oems(self, query: str) -> bool:
        return any(
            term in query
            for term in (
                "all 34",
                "all oems",
                "all configured oems",
                "all companies",
                "every oem",
                "every company",
            )
        )

    def _research_intent_filters(self, query: str) -> list[str]:
        filters: list[str] = []
        if any(term in query for term in ("portfolio", "product range", "all products")):
            filters.append("portfolio_analysis")
        if any(
            term in query
            for term in ("fleet", "route", "duty cycle", "regional freight", "urban logistics")
        ):
            filters.append("fleet_planning")
        if any(
            term in query for term in ("procurement", "choosing between", "shortlist", "best oem")
        ):
            filters.append("procurement_analysis")
        if any(term in query for term in ("strategy", "positioning", "competitive")):
            filters.append("strategy_analysis")
        if any(term in query for term in ("market", "segment", "industry")):
            filters.append("market_analysis")
        return filters

    def _intent_facets(
        self,
        query: str,
        query_type: QueryType,
        manufacturers: list[str],
        products: list[str],
    ) -> list[str]:
        facets: list[str] = []
        if query_type == QueryType.PRODUCT_COMPARISON:
            facets.append("comparison")
        if products or query_type in {QueryType.PRODUCT_DETAIL, QueryType.SPECIFICATION_QUERY}:
            facets.append("product")
        if manufacturers or query_type == QueryType.MANUFACTURER_QUERY:
            facets.append("oem")
        if any(term in query for term in ("procurement", "recommend", "shortlist", "buy")):
            facets.append("procurement")
        if any(term in query for term in ("fleet", "route", "duty cycle", "deployment")):
            facets.append("fleet_planning")
        if any(term in query for term in ("market", "industry", "strategy", "positioning")):
            facets.append("market_intelligence")
        if any(term in query for term in ("portfolio", "all products", "product range")):
            facets.append("portfolio")
        return list(dict.fromkeys(facets))

    def _required_sections(self, intent_facets: list[str], query_type: QueryType) -> list[str]:
        sections = ["Answer", "Research Insights", "Sources"]
        if "comparison" in intent_facets:
            sections.extend(
                [
                    "Technical Analysis",
                    "Commercial Analysis",
                    "Operational Analysis",
                    "Competitive Benchmark",
                    "Procurement Recommendation",
                    "Risk Analysis",
                    "Final Decision",
                ]
            )
        if "oem" in intent_facets and query_type == QueryType.MANUFACTURER_QUERY:
            sections.extend(
                [
                    "Company Position",
                    "Portfolio Overview",
                    "Applications",
                    "Product Families",
                    "Market Strategy",
                    "Upcoming Models",
                    "Competitors",
                ]
            )
        if "fleet_planning" in intent_facets or "procurement" in intent_facets:
            sections.extend(
                [
                    "Recommended Vehicles",
                    "Operational Fit",
                    "Scalability",
                    "TCO Considerations",
                    "Risk Analysis",
                ]
            )
        return list(dict.fromkeys(sections))

    def _required_fields(self, intent_facets: list[str]) -> list[str]:
        fields = ["Powertrain", "Payload", "GVW", "Price", "Primary Application"]
        if "comparison" in intent_facets:
            fields.extend(["Competitors", "Advantages", "Disadvantages"])
        if "procurement" in intent_facets or "fleet_planning" in intent_facets:
            fields.extend(["Service Network", "Scalability", "Risk"])
        return list(dict.fromkeys(fields))


"""
ResearchPlannerAgent â€“ upgraded planner for the DRAF CV-intelligence platform.

Responsibilities
----------------
* Emit the canonical 16-stage execution pipeline.
* Inject optional specialist stages for portfolio / market_intelligence / OEM intents.
* Populate intent_facets when the query-type implies them.
* Set required_sections, required_fields, and decision_mode based on intent.
"""


from app.schemas.enums import QueryType
from app.schemas.research import QueryPlan

# ---------------------------------------------------------------------------
# Canonical 16-stage execution pipeline
# ---------------------------------------------------------------------------
_BASE_STAGES: list[str] = [
    "Query Classification",  # 0
    "Research Planning",  # 1
    "Source Discovery",  # 2
    "Document Reading",  # 3
    "Fact Extraction",  # 4
    "Field Recovery",  # 5
    "Validation",  # 6
    "Conflict Resolution",  # 7
    "Registry Persistence",  # 8
    "Knowledge Graph Update",  # 9
    "Retrieval Assembly",  # 10
    "Competitive Analysis",  # 11  (specialist stages inserted before this)
    "Procurement Analysis",  # 12
    "Decision Synthesis",  # 13
    "Report Generation",  # 14
    "Final Answer Generation",  # 15
]

# Position at which optional specialist stages are inserted
_SPECIALIST_INSERT_POS: int = 11

# ---------------------------------------------------------------------------
# Intent â†’ required_sections mapping
# ---------------------------------------------------------------------------
_COMPARISON_SECTIONS: list[str] = [
    "Technical Analysis",
    "Commercial Analysis",
    "Operational Analysis",
    "Competitive Benchmark",
    "Procurement Recommendation",
    "Risk Analysis",
    "Final Decision",
]

_OEM_SECTIONS: list[str] = [
    "Company Position",
    "Portfolio Overview",
    "Applications",
    "Product Families",
    "Market Strategy",
    "Upcoming Models",
    "Competitors",
]

_FLEET_PROCUREMENT_SECTIONS: list[str] = [
    "Recommended Vehicles",
    "Operational Fit",
    "Scalability",
    "TCO Considerations",
    "Risk Analysis",
]

_DEFAULT_SECTIONS: list[str] = ["Answer", "Research Insights", "Sources"]

# ---------------------------------------------------------------------------
# Required field sets
# ---------------------------------------------------------------------------
_BASE_FIELDS: list[str] = [
    "Payload",
    "GVW",
    "Price",
    "Primary Application",
    "Powertrain",
]

_COMPARISON_EXTRA_FIELDS: list[str] = [
    "Competitors",
    "Advantages",
    "Disadvantages",
]

_PROCUREMENT_FLEET_EXTRA_FIELDS: list[str] = [
    "Service Network",
    "Scalability",
    "Risk",
]

# ---------------------------------------------------------------------------
# Intent-facet derivation from QueryType
# ---------------------------------------------------------------------------
_QUERY_TYPE_FACET_MAP: dict[QueryType, list[str]] = {
    QueryType.PRODUCT_COMPARISON: ["comparison", "product"],
    QueryType.PRODUCT_DETAIL: ["product"],
    QueryType.PRODUCT_LIST: ["product", "fleet_planning"],
    QueryType.SPECIFICATION_QUERY: ["product"],
    QueryType.MANUFACTURER_QUERY: ["oem"],
    QueryType.RESEARCH_QUERY: ["market_intelligence"],
}


# ---------------------------------------------------------------------------
# PlannerAgent
# ---------------------------------------------------------------------------
class PlannerAgent:
    """
    Builds a fully-populated :class:`QueryPlan` from a minimal skeleton.

    The caller is expected to have set at minimum:
        * ``plan.query``
        * ``plan.query_type``
        * ``plan.intent_facets``  (may be empty â€“ will be derived from query_type)

    Everything else is computed here.
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def plan(self, plan: QueryPlan) -> QueryPlan:
        """Enrich *plan* in-place and return it."""
        self._ensure_intent_facets(plan)
        self._set_required_sections(plan)
        self._set_required_fields(plan)
        self._set_decision_mode(plan)
        self._build_execution_stages(plan)
        return plan

    # ------------------------------------------------------------------
    # Step 1 â€“ intent facets
    # ------------------------------------------------------------------

    def _ensure_intent_facets(self, plan: QueryPlan) -> None:
        """
        If intent_facets is empty, derive a sensible default from query_type.
        Existing facets are preserved and deduplicated.
        """
        if not plan.intent_facets:
            plan.intent_facets = list(_QUERY_TYPE_FACET_MAP.get(plan.query_type, ["product"]))
        else:
            # Deduplicate while preserving insertion order
            seen: set[str] = set()
            deduped: list[str] = []
            for facet in plan.intent_facets:
                if facet not in seen:
                    seen.add(facet)
                    deduped.append(facet)
            plan.intent_facets = deduped

        # Normalise all tokens to lowercase
        plan.intent_facets = [f.lower() for f in plan.intent_facets]

    # ------------------------------------------------------------------
    # Step 2 â€“ required sections
    # ------------------------------------------------------------------

    def _set_required_sections(self, plan: QueryPlan) -> None:
        """Populate required_sections only when not already set by upstream."""
        if plan.required_sections:
            return

        facets = set(plan.intent_facets)

        if "comparison" in facets:
            plan.required_sections = list(_COMPARISON_SECTIONS)
        elif "oem" in facets:
            plan.required_sections = list(_OEM_SECTIONS)
        elif "fleet_planning" in facets or "procurement" in facets:
            plan.required_sections = list(_FLEET_PROCUREMENT_SECTIONS)
        else:
            plan.required_sections = list(_DEFAULT_SECTIONS)

    # ------------------------------------------------------------------
    # Step 3 â€“ required fields
    # ------------------------------------------------------------------

    def _set_required_fields(self, plan: QueryPlan) -> None:
        """Build required_fields from the base set plus intent-specific extras."""
        if plan.required_fields:
            return

        fields: list[str] = list(_BASE_FIELDS)
        facets = set(plan.intent_facets)

        if "comparison" in facets:
            fields.extend(_COMPARISON_EXTRA_FIELDS)

        if "procurement" in facets or "fleet_planning" in facets:
            for field in _PROCUREMENT_FLEET_EXTRA_FIELDS:
                if field not in fields:
                    fields.append(field)

        plan.required_fields = fields

    # ------------------------------------------------------------------
    # Step 4 â€“ decision mode
    # ------------------------------------------------------------------

    def _set_decision_mode(self, plan: QueryPlan) -> None:
        """
        Queries that involve procurement-style intent get decision_mode='procurement'.
        All others receive the safe default 'advisory'.
        """
        procurement_facets = {"comparison", "procurement", "fleet_planning"}
        if procurement_facets.intersection(set(plan.intent_facets)):
            plan.decision_mode = "procurement"
        else:
            plan.decision_mode = "advisory"

    # ------------------------------------------------------------------
    # Step 5 â€“ execution stages
    # ------------------------------------------------------------------

    def _build_execution_stages(self, plan: QueryPlan) -> None:
        """
        Compose the execution pipeline from the canonical 16-stage base list,
        optionally inserting one specialist stage at position 11.

        Specialist stage insertion (first matching rule wins):
          portfolio          â†’ 'Portfolio Intelligence'
          market_intelligence â†’ 'Market Strategy Analysis'
          oem (no comparison) â†’ 'OEM Positioning Analysis'
        """
        stages: list[str] = list(_BASE_STAGES)
        facets = set(plan.intent_facets)

        if "portfolio" in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "Portfolio Intelligence")
        elif "market_intelligence" in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "Market Strategy Analysis")
        elif "oem" in facets and "comparison" not in facets:
            stages.insert(_SPECIALIST_INSERT_POS, "OEM Positioning Analysis")

        plan.workflow_steps = stages
        plan.execution_stages = [step.lower().replace(" ", "_") for step in stages]


import re
from urllib.parse import urlparse

from app.schemas.enums import VerificationStatus
from app.schemas.research import ExtractedProduct
from app.services.oem_registry import load_oem_registry
from app.services.zero_placeholder_policy import is_placeholder


class FactValidator:
    def __init__(self) -> None:
        self.cleaner = MenuCleanerAgent()
        self.product_validator = ProductValidatorAgent()
        self.oem_domains = {
            profile.name: tuple(domain.lower() for domain in profile.domains)
            for profile in load_oem_registry()
        }

    def validate(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        accepted: list[ExtractedProduct] = []
        for product in products:
            if not self.product_validator.is_valid_product(product):
                continue
            for label, fact in product.attributes.items():
                fact.value = self.cleaner.clean_value(fact.value)
                if (
                    fact.value == "REJECT"
                    or fact.evidence_weight <= 0
                    or self._source_mismatch(product, fact.source)
                    or not self._field_value_is_plausible(label, fact.value)
                ):
                    fact.verification_status = VerificationStatus.REJECT
                    fact.value = "REJECT"
                elif fact.evidence_weight < 80:
                    fact.verification_status = VerificationStatus.PARTIAL
                else:
                    fact.verification_status = VerificationStatus.VERIFIED
            accepted.append(product)
        return accepted

    def _source_mismatch(self, product: ExtractedProduct, source: str) -> bool:
        if not source:
            return False
        expected_domains = self.oem_domains.get(product.manufacturer, ())
        if not expected_domains:
            return False
        host = urlparse(source).netloc.lower()
        if not host:
            return False
        if any(domain in host for domain in expected_domains):
            return False
        if any(
            token in host
            for token in (
                "cardekho",
                "truckjunction",
                "91trucks",
                "trucksbuses",
                "morth",
                "arai",
                "icat",
                "parivahan",
                "gov",
            )
        ):
            return False
        return True

    def _field_value_is_plausible(self, label: str, value: str) -> bool:
        lowered = label.lower()
        if value == "REJECT" or is_placeholder(value):
            return False
        if lowered in {"payload", "loading capacity", "gvw", "gvw/gtw", "gcw", "gtw"}:
            number = self._max_number(value)
            return number is not None and number > 0
        if "price" in lowered:
            return bool(re.search(r"\d", value))
        if lowered in {"primary application", "secondary application", "target industry"}:
            return len(value.strip()) >= 3 and "view more" not in value.lower()
        if lowered in {"image", "image url"}:
            return not any(
                term in value.lower() for term in ("logo", "banner", "homepage", "generic")
            )
        return True

    def _max_number(self, value: str) -> float | None:
        matches = re.findall(r"\d[\d,]*(?:\.\d+)?", value)
        if not matches:
            return None
        return max(float(item.replace(",", "")) for item in matches)


import re

from app.schemas.research import ExtractedProduct


NAVIGATION_TERMS = (
    "about us",
    "contact us",
    "media center",
    "media centre",
    "news",
    "investor relations",
    "careers",
    "csr",
    "press release",
    "view more",
    "sign in",
)


class NavigationDetectorAgent:
    def is_navigation_text(self, text: str) -> bool:
        lowered = re.sub(r"\s+", " ", text).strip().lower()
        if not lowered:
            return False
        hits = sum(1 for term in NAVIGATION_TERMS if term in lowered)
        menu_density = len(re.findall(r"\b(view more|trucks|tippers|haulage|about us)\b", lowered))
        return hits >= 2 or menu_density >= 5


class MenuCleanerAgent:
    def clean_value(self, value: str) -> str:
        if NavigationDetectorAgent().is_navigation_text(value):
            return "REJECT"
        return re.sub(r"\s+", " ", value).strip()


class ProductValidatorAgent:
    def __init__(self) -> None:
        self.navigation = NavigationDetectorAgent()

    def is_valid_product(self, product: ExtractedProduct) -> bool:
        identity = f"{product.product_name} {product.category} {product.vehicle_type}"
        if self.navigation.is_navigation_text(product.product_name):
            return False
        if not product.product_name.strip():
            return False
        if re.fullmatch(
            r"(official website|homepage|home|about us|contact us)",
            product.product_name.strip(),
            re.IGNORECASE,
        ):
            return False
        return not self.navigation.is_navigation_text(identity)


from dataclasses import dataclass
from datetime import datetime

from app.schemas.research import FactValue


# Source class confidence weights â€” authoritative order per Phase-4/5 spec
SOURCE_CONFIDENCE: dict[str, int] = {
    "oem_pdf": 100,
    "oem_product_page": 95,
    "oem_brochure": 95,
    "vahan": 90,
    "arai": 90,
    "icat": 90,
    "morth": 90,
    "government": 90,
    "truckdekho": 80,
    "cardekho": 80,
    "truck_junction": 80,
    "truckjunction": 80,
    "91trucks": 75,
    "trucksbuses": 73,
    "commercial_vehicle_india": 70,
    "mobility_outlook": 68,
    "dealer": 65,
    "distributor": 65,
    "fleet_catalogue": 60,
    "profile_inference": 55,
    "derived": 55,
    "llm_inferred": 50,
    "gvw_derived": 55,
}

# Fields where numeric proximity check is meaningful
NUMERIC_FIELDS = {
    "payload",
    "gvw",
    "gvw/gtw",
    "gcw",
    "gtw",
    "gross vehicle weight",
    "kerb weight",
    "loading capacity",
    "engine power",
    "torque",
    "battery capacity",
    "range",
    "wheelbase",
}

# Fields that must never be overridden by lower-tier sources
PROTECTED_FIELDS = {
    "primary application",
    "secondary application",
    "target industry",
    "ex-showroom price",
    "market price",
}


@dataclass(frozen=True)
class ResolvedConflict:
    accepted: FactValue
    rejected: list[FactValue]
    reason: str


class ConflictResolutionAgent:
    """Field-aware weighted conflict resolution engine.

    Resolution policy (Phase-4/5):
    1. Weight by source class first (SOURCE_CONFIDENCE table)
    2. Then by freshness (effective_date)
    3. Then by extraction confidence
    4. Then by validation status bonus
    5. Numerically close values from lower-confidence sources are retained
       as alternates rather than overriding the higher-tier value.
    6. If the winning source is stale and a fresher official source exists,
       prefer the fresher official source.
    7. If all evidence is low-confidence (<60), mark field as reviewable.
    """

    def resolve(self, field_name: str, facts: list[FactValue]) -> ResolvedConflict | None:
        valid = [fact for fact in facts if fact.value and fact.value != "REJECT"]
        if not valid:
            return None

        # Sort by composite score descending
        ranked = sorted(valid, key=self._score_tuple, reverse=True)
        accepted = ranked[0]

        # Determine rejects: facts with genuinely different values
        field_lower = field_name.lower()
        rejected = []
        for fact in ranked[1:]:
            if fact.value == accepted.value:
                continue  # Same value, not a real conflict
            rejected.append(fact)

        max_score = self._source_class_score(accepted.recovery_method)
        all_low_confidence = all(self._source_class_score(f.recovery_method) < 60 for f in valid)

        reason_parts = [
            f"Accepted '{field_name}' from source class '{accepted.recovery_method}' "
            f"(weight={max_score}) with composite score {self._score(accepted)}."
        ]
        if rejected:
            reason_parts.append(
                f"{len(rejected)} conflicting value(s) retained as auditable alternates."
            )
        if all_low_confidence:
            reason_parts.append(
                "All evidence is low-confidence (<60). Field flagged for admin review."
            )
        # Stale-winner check: if accepted is older than a rejected official source, warn
        stale_note = self._stale_winner_note(accepted, rejected)
        if stale_note:
            reason_parts.append(stale_note)

        return ResolvedConflict(
            accepted=accepted,
            rejected=rejected,
            reason=" ".join(reason_parts),
        )

    def resolve_batch(self, field_facts: dict[str, list[FactValue]]) -> dict[str, ResolvedConflict]:
        """Resolve conflicts for multiple fields at once."""
        results: dict[str, ResolvedConflict] = {}
        for field_name, facts in field_facts.items():
            result = self.resolve(field_name, facts)
            if result is not None:
                results[field_name] = result
        return results

    def is_procurement_grade(self, field_name: str, fact: FactValue) -> bool:
        """Return True only when evidence meets procurement-grade confidence threshold."""
        class_score = self._source_class_score(fact.recovery_method)
        return class_score >= 65 and fact.confidence >= 70 and fact.value not in ("REJECT", "")

    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
    # Internal scoring
    # â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€

    def _source_class_score(self, method: str) -> int:
        """Return the baseline source-class weight for a recovery method."""
        normalized = method.lower().replace("-", "_").replace(" ", "_")
        # Try exact, then prefix match
        if normalized in SOURCE_CONFIDENCE:
            return SOURCE_CONFIDENCE[normalized]
        for key, weight in SOURCE_CONFIDENCE.items():
            if normalized.startswith(key) or key in normalized:
                return weight
        return 45  # Unknown â€” below dealer tier

    def _score(self, fact: FactValue) -> int:
        method_score = self._source_class_score(fact.recovery_method)
        # Take the maximum of source class, declared evidence_weight, and confidence
        return max(method_score, fact.evidence_weight, fact.confidence)

    def _score_tuple(self, fact: FactValue) -> tuple[int, int, int, int]:
        """Composite sort key: (source_class, freshness, confidence+validation_bonus, evidence_weight)."""
        freshness = self._freshness_score(fact.effective_date)
        # Validation bonus: non-LLM sources get +10
        is_llm = fact.recovery_method in {"llm_inferred", "profile_inference"}
        validation_bonus = 0 if is_llm else 10
        return (
            self._source_class_score(fact.recovery_method),
            freshness,
            fact.confidence + validation_bonus,
            fact.evidence_weight,
        )

    def _freshness_score(self, value: str | None) -> int:
        if not value:
            return 0
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%Y/%m/%d", "%B %Y", "%Y"):
            try:
                dt = datetime.strptime(value, fmt)
                return int(dt.timestamp())
            except ValueError:
                continue
        return 0

    def _close_numeric_match(self, accepted: FactValue, other: FactValue) -> bool:
        """Return True if values are numerically within 3% of each other."""
        left = self._max_number(accepted.value)
        right = self._max_number(other.value)
        if left is None or right is None or left == 0:
            return False
        return abs(left - right) / left <= 0.03

    def _max_number(self, value: str) -> float | None:
        digits = "".join(ch if (ch.isdigit() or ch == ".") else " " for ch in value)
        tokens = [part for part in digits.split() if part]
        if not tokens:
            return None
        try:
            return max(float(item) for item in tokens)
        except ValueError:
            return None

    def _stale_winner_note(self, accepted: FactValue, rejected: list[FactValue]) -> str | None:
        """Warn if accepted source is dated and a fresher official source lost."""
        winner_freshness = self._freshness_score(accepted.effective_date)
        if winner_freshness == 0:
            return None  # Can't determine staleness without date
        for loser in rejected:
            loser_freshness = self._freshness_score(loser.effective_date)
            loser_class = self._source_class_score(loser.recovery_method)
            if (
                loser_freshness > winner_freshness and loser_class >= 80  # OEM or government tier
            ):
                return (
                    f"Warning: winner source may be stale (date={accepted.effective_date}); "
                    f"a fresher official source (date={loser.effective_date}) disagrees. "
                    "Consider re-ingesting from latest OEM evidence."
                )
        return None












