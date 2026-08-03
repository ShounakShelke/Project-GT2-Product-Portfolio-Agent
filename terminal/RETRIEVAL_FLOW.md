# 📚 Retrieval Flow: Multi-DB Waterfall Strategy (v1.5)

## 📌 Overview
The platform uses a **Waterfall Retrieval Strategy**. Instead of querying all databases simultaneously, it follows a prioritized sequence. This optimizes for latency and ensures that the most reliable data source (the "Ground Truth") is used first.

---

## 🗺️ Retrieval Priority Chain

```mermaid
graph TD
    Start[Query Received] --> Step1[1. JSON Knowledge Graph]
    Step1 -->|Structure Found| Step2[2. SQLite DB]
    Step1 -->|Not Found| Step2
    Step2 -->|Specs Found| Step3[3. Neo4j Graph DB]
    Step2 -->|Not Found| Step3
    Step3 -->|Links Found| Step4[4. Vector Store]
    Step3 -->|Not Found| Step4
    Step4 -->|Semantic Match| Step5[5. Deep Research Crawler]
    Step4 -->|Not Found| Step5
    Step5 -->|Web Data| Final[Context Aggregator]
```

---

## 🛠️ Detailed Retrieval Logic

### Phase 1: Structural Lookup (JSON KG)
- **Goal**: Determine if the entity exists and where it fits in the hierarchy.
- **Logic**: Check `OEM` $\rightarrow$ `Category` $\rightarrow$ `Product`.
- **Latency**: Ultra-Low (<10ms).

### Phase 2: Technical Precision (SQLite)
- **Goal**: Fetch exact, immutable technical values.
- **Logic**: Query the `Specifications` table using the `vehicle_id`.
- **Latency**: Low (<50ms).
- **Priority**: This is the primary source for `specification_query`.

### Phase 3: Relationship Mapping (Neo4j)
- **Goal**: Resolve complex links (e.g., "Who is the competitor of X?").
- **Logic**: Traverse graph edges like `COMPETES_WITH` or `BELONGS_TO`.
- **Latency**: Medium (<100ms).
- **Priority**: Primary source for `product_comparison`.

### Phase 4: Semantic Discovery (Vector DB)
- **Goal**: Find "similar" vehicles or application-based matches.
- **Logic**: Perform cosine similarity search on embeddings of vehicle descriptions.
- **Latency**: Medium (<200ms).
- **Priority**: Primary source for `application_query`.

### Phase 5: Real-time Enrichment (Deep Research)
- **Goal**: Fill gaps in local data or fetch the latest market trends.
- **Logic**: Trigger `CrawlerAgent` $\rightarrow$ Tavily API $\rightarrow$ Fact Extraction.
- **Latency**: High (2s - 10s).
- **Priority**: Last resort or primary for `deep_research_query`.

---

## ⚡ Performance Considerations

### Why this order?
1. **Cost**: Local lookups are free; Web APIs cost money.
2. **Speed**: JSON/SQL are orders of magnitude faster than Web Crawling.
3. **Reliability**: Local curated data is more trusted than raw web HTML.

### Caching Strategy
The system implements a **Result Cache**. If a query with the same intent and entities is repeated, the system retrieves the aggregated context from the cache, bypassing the entire waterfall and reducing response time from seconds to milliseconds.

### Bypass Logic
For `specification_query` with a single vehicle, if SQLite returns a complete fact sheet, the system can **bypass the LLM entirely** and return the raw data, achieving near-instant response times.