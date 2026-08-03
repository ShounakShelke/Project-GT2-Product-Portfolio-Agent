# Implementation Walkthrough: Intent-Based Retrieval & LiteLLM Integration

I have successfully completed the architectural changes required to transform the system into an intent-driven pipeline with advanced token tracking.

## 1. Intent-Based Markdown Templates

We introduced specific formatting structures for different types of queries to ensure outputs are concise and professional.

### [NEW] Markdown Templates
*   [PRODUCT_COMPARISON.md](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/templates/PRODUCT_COMPARISON.md): Forces side-by-side spec comparison and recommendation.
*   [PRODUCT_DETAIL.md](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/templates/PRODUCT_DETAIL.md): Highlights GVW, Payload, and best use cases.
*   [PROCUREMENT_QUERY.md](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/templates/PROCUREMENT_QUERY.md): Focuses on TCO, fleet fit score, and compliance risk.
*   [DEFAULT.md](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/templates/DEFAULT.md): A fallback strict bullet-point template for general intelligence queries.

## 2. Adaptive Neo4j Retrieval Pipeline

The pipeline now utilizes a 3-tier fallback strategy inside [orchestrator.py](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/agents/orchestrator.py) before triggering a web crawl:

1.  **Tier 1: Pre-saved Intent Cypher:** Maps the `QueryType` to highly optimized, validated Cypher queries.
2.  **Tier 2: Custom Cypher Generation:** If Tier 1 fails, the LLM dynamically generates a schema-aware Cypher query to extract the specific data needed.
3.  **Tier 3: Live Web Crawl:** If the Knowledge Graph completely lacks the data, the agent falls back to scraping OEM websites via Tavily/Firecrawl.

## 3. LiteLLM Proxy Token Monitoring

I have updated [monitoring.py](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/agents/monitoring.py) and [metrics.py](file:///c:/Users/HP/Desktop/Tata%20Motors%20Digital%20AI%20Labs/Project%20GT2/apps/backend/app/api/metrics.py) to structure token metrics using the **LiteLLM Proxy format**.

> [!TIP]
> **Token Tracking Active**
> The backend now tracks LLM queries (Gemini/Groq) and Web Search API (Tavily/Firecrawl) costs. The frontend receives this aggregated payload during every query and on the dashboard metrics route.

## Verification

The backend has been verified for syntax correctness, and the new templates are properly loaded. You can now test this by entering a query like:

> *"Compare Tata Ace EV with Mahindra Jeeto in terms of payload and range."*

The backend will automatically detect `PRODUCT_COMPARISON`, fetch the corresponding cypher query, retrieve data, format it against `PRODUCT_COMPARISON.md`, log the LiteLLM proxy token consumption, and stream it to the frontend.
