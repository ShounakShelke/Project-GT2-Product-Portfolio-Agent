import asyncio
import json
import os
from collections.abc import AsyncGenerator
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.competitive_analysis import CompetitiveAnalysisAgent
from app.agents.conflict_resolution import ConflictResolutionAgent
from app.agents.decision import DecisionAgent
from app.agents.discovery import SourceDiscoveryService
from app.agents.extraction import ExtractionAgent
from app.agents.gvw_recovery import GVWRecoveryAgent
from app.agents.planner import PlannerAgent
from app.agents.procurement_analysis import ProcurementAnalysisAgent
from app.agents.query_router import QueryRouter
from app.agents.reader import PDFReader, WebReader
from app.agents.recovery import RecoveryOrchestrator
from app.agents.report_agent import ReportAgent
from app.agents.response_style import ResponseStyleAgent
from app.agents.upcoming_model import UpcomingModelAgent
from app.agents.validation import FactValidator
from app.ingestion.framework import IngestionFramework
from app.repositories.knowledge_repository import KnowledgeRepository
from app.retrieval.hybrid_retrieval import HybridRetrievalService
from app.schemas.enums import SourceType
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


class ResearchAgent:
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

    async def run(self, request: QueryRequest) -> AgentReport:
        report = None
        async for event in self.stream(request):
            if event["type"] == "report":
                report = AgentReport.model_validate(event["payload"])
        if report is None:
            raise RuntimeError("Research pipeline did not produce a report")
        return report

    async def stream(self, request: QueryRequest) -> AsyncGenerator[dict, None]:  # noqa: C901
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

        # â”€â”€ Stage 0: Query Classification â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log(f"> {request.query}")
        yield log("Analyzing query and classifying intentâ€¦")
        yield {"type": "step", "payload": {"activeStep": 0}}
        await pause()

        plan = self.router.classify(request.query)
        if "out_of_scope" in plan.filters:
            yield log("Query is outside the supported commercial-vehicle scope", "warn")
        else:
            facets = ", ".join(plan.intent_facets) if plan.intent_facets else "general"
            yield log(f"Query classified as {plan.query_type.value} | facets: {facets}", "ok")

        # â”€â”€ Stage 1: Neo4j Knowledge Graph Search (Primary) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Searching Neo4j Knowledge Graph for existing intelligenceâ€¦")
        yield {"type": "step", "payload": {"activeStep": 1}}
        await pause()

        # Fast path: Neo4j Cypher query
        cypher_query = """
        MATCH (n)
        WHERE toLower(n.name) CONTAINS toLower($query) OR toLower(n.model_name) CONTAINS toLower($query)
        RETURN n
        LIMIT 20
        """
        try:
            neo4j_results = await self.graph_db.execute_cypher(
                cypher_query, parameters={"query": request.query}
            )
        except GraphConfigurationError as exc:
            neo4j_results = []
            yield log(f"Neo4j unavailable: {exc}. Continuing with local portfolio intelligence.", "warn")
        except Exception as exc:
            neo4j_results = []
            yield log(f"Neo4j query failed: {exc}. Continuing with local portfolio intelligence.", "warn")

        if neo4j_results:
            yield log(
                f"Found {len(neo4j_results)} matching entities in Neo4j. Bypassing web search.",
                "ok",
            )
            plan.required_sections = ["standard"]
            # Proceed directly to final answer generation using Neo4j data

            # â”€â”€ Stage 16: Final Answer Generation â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
            yield log("Generating final consultant-grade answer from Neo4jâ€¦")
            yield {"type": "step", "payload": {"activeStep": 16}}
            await pause()

            # Construct a dummy report to hold the answer
            report = AgentReport(
                query=request.query,
                answer="",
                sources=[],
                trustScore=95,
                executiveSummary="",
                retrievalDiagnostics=RetrievalDiagnostics(
                    structuredResultsFound=0,
                    exactResultsFound=0,
                    vectorResultsFound=0,
                    graphResultsFound=len(neo4j_results),
                    sourceCount=0,
                    productCount=len(neo4j_results),
                ),
            )

            # Generate answer using live service but with Neo4j context
            # We mock 'products' with the neo4j results for the LLM
            live_answer = await self.live.generate_answer(
                plan.query,
                report.answer,
                [],  # documents
                neo4j_results,  # products (from neo4j)
                report.sources,
                competitive_benchmarks=[],
                procurement_assessments=[],
                risk_assessments=[],
                decision_summaries=[],
                response_style=self.style_agent.classify(plan, neo4j_results),
            )
            if live_answer:
                report.answer = live_answer
                report.executiveSummary = live_answer
                yield log("LLM synthesis completed with Neo4j context", "ok")

            yield {"type": "report", "payload": report.model_dump(mode="json")}
            return

        yield log("No relevant data found in Neo4j. Falling back to internet researchâ€¦", "warn")

        # â”€â”€ Stage 1b: Research Planning (Fallback) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Building structured research planâ€¦")
        plan = self.planner.plan(plan)
        sections = ", ".join(plan.required_sections[:4]) if plan.required_sections else "standard"
        yield log(
            f"Research plan: {len(plan.workflow_steps)} stages | "
            f"mode={plan.decision_mode} | sections: {sections}â€¦",
            "ok",
        )

        # â”€â”€ Stage 2: Source Discovery â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Discovering official OEM and authoritative sourcesâ€¦")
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

        # â”€â”€ Stage 3â€“4: Document Reading â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Reading source documentsâ€¦")
        yield {"type": "step", "payload": {"activeStep": 3}}
        await pause()

        documents = []
        web_count = sum(1 for s in sources if s.source_type != SourceType.PDF)
        pdf_count = sum(1 for s in sources if s.source_type == SourceType.PDF)

        if web_count:
            yield log(f"Reading {web_count} webpage(s)â€¦")
        if pdf_count:
            yield {"type": "step", "payload": {"activeStep": 4}}
            yield log(f"Reading {pdf_count} PDF/brochure(s)â€¦")
            await pause()

        for source in sources:
            reader = self.pdf_reader if source.source_type == SourceType.PDF else self.web_reader
            try:
                doc = await reader.read(source)
                documents.append(doc)
                yield log(f"Read {source.source_type.value}: {source.title}", "ok")
            except Exception as exc:
                yield log(f"Read failed: {source.title} â€” {exc!s:.80}", "warn")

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

        # â”€â”€ Stage 5: Fact Extraction â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Extracting structured facts from documentsâ€¦")
        yield {"type": "step", "payload": {"activeStep": 5}}
        await pause()

        for doc in documents:
            await self.vector.index(doc.source_url, doc.raw_text)

        products = await self.extractor.extract(plan, documents)
        yield log(f"Extracted {len(products)} product record(s) from documents", "ok")
        self.storage.store_extractions(products)

        # â”€â”€ Stage 6: Field Recovery â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Running field recovery: Application, Payload, GVW/GCW/GTW, Priceâ€¦")
        yield {"type": "step", "payload": {"activeStep": 6}}
        await pause()

        # Stage 6a: Enhanced multi-tier recovery (including web search)
        enhanced_recovery = EnhancedRecoveryPipeline()
        fields_to_recover = ["Price", "Payload", "GVW", "Passengers", "Range", "Application"]
        products = await enhanced_recovery.recover_missing_fields(products, fields_to_recover)

        # Stage 6b: Auto-classify vehicles by GVW and keyword detection
        for product in products:
            product = VehicleClassifier.update_product_classification(product)
            yield log(
                f"Classified {product.product_name} as {product.vehicle_type} (confidence: {product.classification_confidence}%)",
                "ok",
            )

        yield log(
            "Field recovery complete â€” piped through EnhancedRecoveryPipeline (6 tiers including web search)",
            "ok",
        )

        # â”€â”€ Stage 7: Validation â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Cross-validating facts and source ownershipâ€¦")
        yield {"type": "step", "payload": {"activeStep": 7}}
        await pause()

        products = self.validator.validate(products)
        yield log(f"Validated {len(products)} product record(s)", "ok")

        # â”€â”€ Stage 8: Conflict Resolution â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Resolving conflicting field values with weighted evidenceâ€¦")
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

        # â”€â”€ Stage 9: Registry Persistence â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Persisting verified facts to product registryâ€¦")
        yield {"type": "step", "payload": {"activeStep": 9}}
        await pause()

        if self.repository and products:
            await self.repository.save_products(products, sources)
            yield log(
                "Product registry updated â€” registry is now the shared source for "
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

        # â”€â”€ Stage 10: Knowledge Graph Update â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Updating vehicle-intelligence knowledge graphâ€¦")
        yield {"type": "step", "payload": {"activeStep": 10}}
        await pause()
        entities, relationships = self.graph_builder.build(products)
        yield log(
            f"Knowledge graph: {len(entities)} entities, "
            f"{len(relationships)} relationships indexed",
            "ok",
        )

        # â”€â”€ Stage 11: Retrieval Assembly â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Assembling hybrid retrieval context (structured + graph + vector)â€¦")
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

        # â”€â”€ Stage 11.5: Response Style Classification â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Classifying dynamic response styleâ€¦")
        response_style = self.style_agent.classify(plan, products)
        plan.response_style_type = response_style.style_type.value
        yield log(f"Response style: {response_style.style_type.value}", "ok")

        # â”€â”€ Stage 12: Competitive Analysis â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Running competitive analysisâ€¦")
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

        # â”€â”€ Stage 13: Procurement Analysis â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Running procurement and risk analysisâ€¦")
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

        # â”€â”€ Stage 14: Decision Synthesis â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Synthesizing procurement decision and trust scoresâ€¦")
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

        # â”€â”€ Stage 15: Report Generation â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Generating structured sectioned reportâ€¦")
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

        # Merge source references â€” Tier 1 and Tier 2 first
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

        # Enforce 5-source minimum â€” emit diagnostics if shortfall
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

        # â”€â”€ Stage 16: Final Answer Generation â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Generating final consultant-grade answerâ€¦")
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

        # â”€â”€ Finalise â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
        yield log("Preparing source and diagnostic summaryâ€¦")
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


