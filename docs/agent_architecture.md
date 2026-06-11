# Agent Architecture

DRAF uses a staged agent workflow coordinated by `ResearchAgent`.

## Agents And Responsibilities

| Agent | Path | Responsibility |
|---|---|---|
| Query Router | `backend/app/agents/query_router.py` | Classifies product, comparison, portfolio, recommendation, fleet, procurement, strategy, market, and out-of-scope queries. |
| Planner Agent | `backend/app/agents/planner.py` | Builds visible workflow stages and inserts specialized procurement/fleet/strategy phases. |
| Discovery Agent | `backend/app/agents/discovery.py` | Returns verified seed sources and official registry evidence sources. |
| Live Research Service | `backend/app/services/live_research.py` | Adds Tavily/Firecrawl source discovery and Gemini/Groq answer synthesis when live provider use is enabled. |
| OEM Discovery Agent | `backend/app/agents/oem_discovery_agent.py` | Provides recursive domain-bound discovery for official product pages, downloads, media, news, and PDFs. |
| Web Reader | `backend/app/agents/reader.py` | Reads HTML or seed text into raw documents. |
| PDF Reader | `backend/app/agents/reader.py` | Treats PDFs as first-class source documents. |
| Extraction Agent | `backend/app/agents/extraction.py` | Extracts seed products and document-derived product families. |
| Validation Agent | `backend/app/agents/validation.py` | Validates facts and rejects unsupported values. |
| Knowledge Agent | `backend/app/services/knowledge_graph.py` | Builds graph entities and relationships. |
| Retrieval Agent | `backend/app/retrieval/hybrid_retrieval.py` | Merges structured, exact, graph, and vector retrieval hits. |
| Report Agent | `backend/app/agents/report_agent.py` | Generates analyst-style answers while keeping source URLs in the dedicated source payload. |
| Portfolio DOCX Builder | `backend/app/services/portfolio_docx.py` | Generates Word portfolio tables with embedded image media from backend discovery, reading, extraction, and validation. |
| Portfolio Intelligence Service | `backend/app/services/portfolio_intelligence.py` | Builds grouped category portfolio reports, tiered source/trust metadata, missing-field recovery, upcoming-model candidates, and DOCX input. |
| Image Intelligence Service | `backend/app/services/image_intelligence.py` | Parses Google CSE/Tavily image candidates, YouTube thumbnails, image geometry checks, and Gemini Vision validation. |

## Query-Time Pipeline

```text
classify
plan
discover
live web search
read
normalize ingestion records
index raw text
extract products
validate facts
build OEM coverage
build graph
retrieve context
generate Answer
prepare source summary
store report
```

## Portfolio Preview And DOCX Pipeline

```text
OEM name
portfolio preview request
build tiered source list
read webpages and PDFs
extract and validate products
recover price/payload when possible
score source trust
filter and Groq-validate upcoming model candidates
group vehicles by category
return PortfolioReport JSON
reuse PortfolioReport for DOCX category tables
```

## Special Behavior

- Recommendation/procurement intent is detected before manufacturer fallback.
- Multi-OEM queries track every requested OEM in `oemCoverage`.
- Missing requested evidence is shown explicitly instead of silently omitting OEMs.
- Ashok Leyland and Daimler India/BharatBenz now use official evidence bootstrap sources for portfolio extraction.
- Portfolio generation is separated from chatbot and returns a DOCX artifact through `/portfolio/docx`.
- Portfolio preview is available through `/portfolio/preview` and returns grouped category JSON for the frontend.
- Portfolio columns support add, edit, and delete operations in the right panel before DOCX generation.
- Portfolio DOCX output enforces the fixed business-facing columns: image, name, application, price, payload, GVW, passengers, and range.
- Portfolio DOCX output renders separate category tables for SCV, LCV, ICV, MCV, HCV, Bus, EV, and Other.
- Portfolio DOCX generation filters portfolio/category/company pages so only actual vehicle rows are written.
- Portfolio DOCX image cells use live image discovery when enabled and never print placeholder image text in the report.
- Google CSE and Tavily are supported image candidate sources; Gemini Vision can validate product-specific image matches when enabled.
- Portfolio DOCX tables keep price and payload cells free of internal source/debug labels.
- Portfolio DOCX generation derives payload from GVW and kerb/unladen/tare weight when explicit payload evidence is unavailable, while showing only the final value.
- Portfolio DOCX output places the report date/time above the category tables, then Upcoming Models and Sources after the tables.
- Upcoming Models only accepts future vehicle/product candidates. Generic news, marketplace text, ARAI boilerplate, workshops, people visits, and old launches are rejected. When live Groq is configured, Groq validates and rewrites candidates before display.
- Chatbot answer bodies contain no duplicate source URL lists; source references stay in the frontend Sources panel.

Comparison and recommendation logic currently lives in report synthesis and can be split into dedicated agents later without changing the API contract.

## Enterprise Agent Roadmap

Current portfolio intelligence is still partly request-time. The enterprise target is to split the platform into durable services:

- Ingestion service for scheduled discovery of OEM pages, PDFs, images, dealer records, tenders, and commercial vehicle sources.
- Extraction service with source-specific adapters for OEMs, Cardekho, Truck Junction, Commercial Vehicle India, native PDFs, scanned PDFs, and technical sheets.
- Validation service for fact verification, source conflict resolution, mandatory production image validation, and review-queue creation.
- Knowledge service for persistent facts, source provenance, embeddings, graph relationships, and reconciliation history.
- Reporting and Query services that use the knowledge base first and live research only as a controlled recovery layer.
