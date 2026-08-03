# Performance Report
**Generated:** 2026-07-06T13:12:28.829354+00:00

## Latency Analysis

| Metric | Value |
|--------|-------|
| Min Latency | 4ms |
| Max Latency | 158185ms |
| Avg Latency | 72522ms |

## Latency by Question

| ID | Question | Latency | LLM | Cache |
|----|----------|---------|-----|-------|
| BQ-01 | What is the payload capacity of Altigreen neE… | 74666.4ms | NO | MISS |
| BQ-02 | Compare Tata Ace Gold vs Mahindra Treo Zor fo… | 3.5ms | NO | HIT |
| BQ-03 | Which electric commercial vehicle has the hig… | 62476.3ms | NO | MISS |
| BQ-04 | What are the battery capacity and motor speci… | 158184.6ms | NO | MISS |
| BQ-05 | Recommend a vehicle for cold chain logistics … | 67278.5ms | NO | MISS |

## System Bottleneck Analysis

Queries with LLM = YES are bounded by LLM API latency (~1-3s).
Queries with LLM = NO are bounded by retrieval latency (<200ms).
Cache hits eliminate retrieval entirely (<50ms).

## Recommendations

1. Pre-warm Redis cache with top-50 expected queries at startup.
2. Enable Neo4j for relationship queries to replace JSON KG.
3. Use Qdrant persistent mode (not in-memory) for cross-session vector retention.
4. Use Gemini Flash (not Pro) for formatting to reduce LLM latency.