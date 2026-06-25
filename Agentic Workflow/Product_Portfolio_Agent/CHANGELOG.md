# CHANGELOG

All notable changes to the Product Portfolio Agent are documented here.

---

## v0.6 — Agentic Architecture Migration & Knowledge Graph Integration

### Added

* **Full Agentic Architecture migration plan** (`AgenticWorkflow.md`): Documents the transition from monolithic pipeline to a multi-agent system with dedicated Query Planner, Research, Validation, Knowledge Graph, Comparative Analysis, Portfolio Generator, and Report Formatter agents.
* **Research & Deployment documentation** (`R24.md`): Comprehensive research on Sentiment Analysis providers (Tavily, Firecrawl, Exa, Reddit), Neo4j/GraphRAG/Graph Embeddings, Databricks integration (Delta Lake, Spark), and Development/Production deployment architectures.
* **Validation and verification framework** (`validation.py`, `verification.py`): Strict validation checks for missing fields, invalid payload/GVW, invalid vehicle categories, duplicate vehicle deduplication (Levenshtein-based), broken sources, image URL validation, and confidence scoring.
* **Neo4j synchronization services** (`graph_service.py`, `graph_sync.py`): Async Neo4j GraphDatabase client and `GraphSyncAgent` that writes verified product data into the knowledge graph using idempotent `MERGE` queries.
* **Sentiment analysis framework** (`sentiment_service.py`): Multi-source sentiment aggregation using Tavily search, Exa semantic search, and Gemini LLM synthesis. Exposes `get_sentiment()`, `aggregate_reviews()`, `vehicle_sentiment()`, `oem_sentiment()`.
* **One-shot Neo4j import Cypher file** (`Neo4j_KG.cypher`): Fully idempotent Cypher script covering node types (OEM, Vehicle, Category, Source, Brochure, Market, Dealer, Battery, Sentiment, LaunchEvent, Report, CompetitorGroup) and relationships (MANUFACTURES, BELONGS_TO, COMPETES_WITH, HAS_SOURCE, HAS_BROCHURE, HAS_VARIANT, HAS_SENTIMENT, LAUNCHED_IN, AVAILABLE_IN, SIMILAR_TO, ALTERNATIVE_TO, INCLUDED_IN). Includes constraints and indexes.
* **Comparative analysis engine** (`comparative_engine.py`): LLM-powered segment-wise comparison of any OEM against Tata Motors CV golden benchmark, generating structured strengths, weaknesses, market position, and competitiveness score.
* **Recommendation engine** (`recommendation_engine.py`): Portfolio-level gap analysis and strategic recommendations based on segment competitiveness scores and missing segment identification.
* **Agent workflow documentation** (`AgenticWorkflow.md`): Full agent responsibility matrix, data flow diagram, migration plan, and desired pipeline flow from Search API → Crawlee → PostgreSQL → Neo4j → Embeddings → Portfolio Generator.

### Modified

* **`product_portfolio_agent.py`** (Orchestrator): Integrated `sentiment_service`, `comparative_engine`, `recommendation_engine`, `validation`, and `verification` agents into the main pipeline. The `generate_product_portfolio()` function signature and `ProductPortfolioResult` return type are **fully backward compatible**.

### Backward Compatibility

* `generate_product_portfolio(company_name)` returns the same `ProductPortfolioResult` with all 6 subsections intact.
* New fields (`segment_comparisons_structured`, `portfolio_recommendations`, `oem_sentiment`) are appended as optional attributes; they do not break any existing downstream consumers.

---

## v0.5 — Enhanced Comparative Analysis Engine & Report Generation

### Added

* Segment-wise comparative assessment vs Tata Motors CV in the DOCX report.
* Narrative strengths/weaknesses per segment using Gemini LLM.
* `SegmentComparison` schema with `strengths`, `weaknesses`, `market_position`, `recommendation`, and `segment_competitiveness_score`.
* `portfolioBreadthScore` metric on `PortfolioReport`.
* Neo4j relationship types: `COMPETES_WITH`, `SIMILAR_TO`, `ALTERNATIVE_TO`, `BELONGS_TO`.
* Tata golden benchmark integration from `TATA_MOTORS_CV.json`.

---

## v0.4 and earlier

* Initial multi-source search pipeline.
* Tavily + Claude LLM synthesis.
* Delta Lake knowledge base caching.
* DOCX report generation.
