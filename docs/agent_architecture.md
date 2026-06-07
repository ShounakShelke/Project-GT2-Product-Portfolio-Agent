# Agent Architecture

DRAF uses a staged agent workflow coordinated by `ResearchAgent`.

## Agents And Responsibilities

| Agent | Path | Responsibility |
|---|---|---|
| Query Router | `backend/app/agents/query_router.py` | Classifies product, comparison, portfolio, recommendation, fleet, procurement, strategy, market, and out-of-scope queries. |
| Planner Agent | `backend/app/agents/planner.py` | Builds visible workflow stages and inserts specialized procurement/fleet/strategy phases. |
| Discovery Agent | `backend/app/agents/discovery.py` | Returns verified seed sources and official registry evidence sources. |
| OEM Discovery Agent | `backend/app/agents/oem_discovery_agent.py` | Provides recursive domain-bound discovery for official product pages, downloads, media, news, and PDFs. |
| Web Reader | `backend/app/agents/reader.py` | Reads HTML or seed text into raw documents. |
| PDF Reader | `backend/app/agents/reader.py` | Treats PDFs as first-class source documents. |
| Extraction Agent | `backend/app/agents/extraction.py` | Extracts seed products and document-derived product families. |
| Validation Agent | `backend/app/agents/validation.py` | Validates facts and rejects unsupported values. |
| Knowledge Agent | `backend/app/services/knowledge_graph.py` | Builds graph entities and relationships. |
| Retrieval Agent | `backend/app/retrieval/hybrid_retrieval.py` | Merges structured, exact, graph, and vector retrieval hits. |
| Report Agent | `backend/app/agents/report_agent.py` | Generates dynamic analyst-style answers with Research Insights. |
| Trust Agent | `backend/app/services/trust_engine.py` | Computes trust score, evidence count, and cross-verification status. |

## Query-Time Pipeline

```text
classify
plan
discover
read
normalize ingestion records
index raw text
extract products
validate facts
build OEM coverage
build graph
retrieve context
generate answer
score trust
store report
```

## Special Behavior

- Recommendation/procurement intent is detected before manufacturer fallback.
- Multi-OEM queries track every requested OEM in `oemCoverage`.
- Missing requested evidence caps trust instead of silently omitting OEMs.
- Ashok Leyland and Daimler India/BharatBenz now use official evidence bootstrap sources for portfolio extraction.

Comparison and recommendation logic currently lives in report synthesis and can be split into dedicated agents later without changing the API contract.
