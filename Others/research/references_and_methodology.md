# Data References & Methodology

**Project:** Deep Research Agent — Architectural Comparison of Enterprise AI Systems With and Without Knowledge Graphs
**Workbook:** `DeepResearchAgent_KG_Benchmark.xlsx`

## How to read this file honestly

This dataset is **simulated** — it was generated with Python (`numpy`/`pandas`), not measured from a live product or test harness. What *is* real is the literature below: the directional trends in the workbook (GraphRAG/graph-native systems generally showing lower token usage, better multi-hop reasoning, and more explainable retrieval than plain RAG, with a mixed picture on latency) are consistent with what's reported in the sources cited here. The specific numbers in each row are illustrative, not measured — I want to be upfront about that distinction rather than let the file imply otherwise.

The literature is also **not unanimous** — some studies find GraphRAG adds latency or underperforms plain RAG on time-sensitive/simple factual queries. That mixed picture is noted below so the workbook doesn't misrepresent the field as one-sided.

---

## 1. Real sources used to ground the assumption ranges

| # | Source | Type | Key finding used | Informs |
|---|---|---|---|---|
| 1 | Edge et al., "From Local to Global: A Graph RAG Approach to Query-Focused Summarization", Microsoft Research, arXiv:2404.16130 | Research paper | On global queries over million-token corpora, GraphRAG wins 70–80% of head-to-head comparisons vs. vector RAG, at the cost of far more LLM calls during indexing | `architecture_metrics`, `reasoning_quality` (quality/latency trade-off) |
| 2 | Microsoft Research, "BenchmarkQED: Automated benchmarking of RAG systems" (LazyGraphRAG), microsoft.com/research/blog | Blog + benchmark tool | LazyGraphRAG won 96/96 comparisons vs. vector RAG, LightRAG, RAPTOR at a small fraction of indexing cost | `architecture_metrics`, `knowledge_graph_stats` (indexing cost/reuse trend) |
| 3 | "RAG vs. GraphRAG: A Systematic Evaluation and Key Insights", arXiv:2502.11371 | Research paper | Community-GraphRAG has the lowest retrieval latency in some configurations; plain RAG is stronger on inference/summarization-style queries, GraphRAG stronger on comparison/temporal multi-hop queries | `reasoning_quality`, `repeated_queries` |
| 4 | Han et al. (2025), cited in ICLR 2026 paper "GraphRAG-Bench", openreview.net/pdf?id=i9q9xDMjG7 | Research paper | GraphRAG showed 13.4% lower accuracy than vanilla RAG on Natural Questions, with a 16.6% accuracy drop on time-sensitive queries; +4.5% reasoning gain on HotpotQA multi-hop questions came with 2.3x higher latency (Zhou et al., 2025) | Counter-evidence noted in §2 below; tempers the `reasoning_quality` and `architecture_metrics` ranges so GraphRAG/Profolio aren't shown as unconditionally superior |
| 5 | "GraphRAG vs. Basic RAG vs. LLMs: How We Cut Token Usage by 90%", Medium, June 2026 | Blog / practitioner benchmark | Context token usage cut ~90% (4,399 → 440 tokens/query) using GraphRAG + TigerGraph on a 108.9M-token corpus | `architecture_metrics` (TokenInput/ContextTokens), `repeated_queries` (token decay) |
| 6 | "Graph-Augmented Retrieval for Cross-Entity Financial Sentiment Analysis", arXiv:2606.00062 | Research paper | Graph-RAG showed 22.6% higher mean latency than general RAG (9.03s vs 7.37s) but much lower latency variance (more deterministic response times); also used 79% more tokens in that specific pipeline | Counter-evidence noted in §2; used to justify realistic variance/noise in `architecture_metrics.Latency_ms` rather than a clean linear improvement |
| 7 | Neo4j, "The GraphRAG manifesto: Adding knowledge to GenAI", neo4j.com/blog/genai | Vendor blog | Writer's GraphRAG-based system scored 86% on the RobustQA framework vs. 33–76% for competitors, using ~1/3 fewer tokens, at equivalent-or-better latency | `architecture_metrics`, `enterprise_impact` (ROI narrative) |
| 8 | Neo4j, "How to improve multi-hop reasoning with knowledge graphs and LLMs", neo4j.com/blog/genai | Vendor blog | Vector-only RAG struggles with multi-hop/multi-entity questions because it lacks awareness of how retrieved facts connect | `reasoning_quality.ReasoningDepth`, `reasoning_quality.MultiHop` |
| 9 | Neo4j Labs, "Neo4j Agent Memory" / "Why Neo4j? Graph-Native Memory Architecture", neo4j.com/labs/agent-memory | Product docs | Graph-native memory stores three layers (conversations, entities, reasoning) in one graph, enabling millisecond multi-hop queries impractical in relational stores | `knowledge_graph_stats.MemoryPersistence` concept, `architecture_metrics.MemoryPersistence` |
| 10 | "Engineering the RAG Stack: A Comprehensive Review...", arXiv:2601.05264 (§5.5, Neo4j as foundation for GraphRAG) | Research review | Neo4j's property-graph model and Cypher traversal underpin production GraphRAG systems (Microsoft GraphRAG, MedGraphRAG) for scalable entity retrieval and evidence traceability | `entity_relationships`, `research_sources.ExtractionMethod` |
| 11 | "How to evaluate NoSQL Database Paradigms for Knowledge Graph Processing", arXiv:2602.07612 | Research paper | Neo4j's Cypher supports multi-hop traversal and subgraph matching as core KG operations | `knowledge_graph_stats.TraversalDepth`, `.AverageHopCount` |

---

## 2. Where the literature disagrees (kept in, not smoothed over)

- **Accuracy isn't always higher for graph-based retrieval.** Han et al. (2025) found GraphRAG underperformed vanilla RAG by 13.4% on Natural Questions, especially on time-sensitive queries (source #4). GraphRAG-Bench (ICLR 2026) found only a modest +4.5% multi-hop gain on HotpotQA, paired with 2.3x higher latency (source #4).
- **Latency isn't always lower.** The financial-sentiment study (source #6) measured 22.6% higher mean latency for Graph-RAG, alongside 79% more tokens used — the opposite direction from sources #2, #5, and #7.
- **Takeaway used in this workbook:** graph-augmented approaches trend toward better multi-hop reasoning, explainability, and (in several but not all benchmarks) lower token cost — but the size and even direction of the effect varies by corpus, query type, and implementation. The workbook's ranges lean on the more common findings (net improvement) while the added noise/variance in each metric reflects that this is not a universal, guaranteed effect.

---

## 3. Sheet-by-sheet: which real material shaped which columns

| Excel Sheet | Rows | Real-world grounding used |
|---|---|---|
| Architecture Metrics | 250 | Token/latency/accuracy directional ranges from sources #1, #2, #5, #6, #7 |
| Repeated Queries | 500 | Query-repetition / caching improvement trend from BenchmarkQED's lazy-evaluation reuse concept (#2) and token-decay pattern from #5 |
| KG Stats | 250 | Graph growth, traversal depth, and hop-count concepts from Neo4j Cypher/traversal docs (#9, #11) |
| Entity Relationships | 600 | Entity/relationship-triple structure and extraction pipeline concept from #10 |
| Research Sources | 250 | Document-ingestion → entity/relationship extraction pipeline concept from #10 |
| Reasoning Quality | 250 | Multi-hop reasoning gap between vector RAG and graph retrieval from #3, #4, #8 |
| Enterprise Impact | 250 | ROI/business-value narrative loosely modeled on Neo4j's Writer RobustQA case (#7) and Neo4j Agent Memory value proposition (#9) |

---

## 4. Domain reference lists (context only, not sourced facts)

Used only to make rows read as a plausible Commercial Vehicle Manufacturing domain — not derived from any filing or dataset:
- **OEMs:** Tata Motors, Ashok Leyland, Mahindra, Eicher, BharatBenz, Volvo, Scania, Force Motors, Piaggio, VE Commercial Vehicles
- **Vehicle categories:** LCV, MCV, HCV, SCV, Pickup, Bus, Electric Bus, Electric Truck, Tipper, Tractor
- **Markets:** India, Middle East, Africa, Europe, Asia Pacific, South America
- **Departments:** Engineering, Sales, Marketing, Procurement, Strategy, R&D, Management

---

## 5. Architecture naming used in this workbook

| Name in workbook | Concept modeled |
|---|---|
| Deep Research | Iterative search agent, no persistent structured memory (baseline) |
| Agentic RAG | Tool-using agent with unstructured vector retrieval |
| GraphRAG | Retrieval augmented by a knowledge-graph layer (per sources #1–#8) |
| Profolio | Full graph-native architecture with persistent enterprise memory + multi-hop traversal (per sources #9–#11) |

---

## 6. Reusable prompt (paste into an LLM IDE to regenerate this dataset)

```
Generate a synthetic benchmark dataset comparing four AI architectures —
Deep Research, Agentic RAG, GraphRAG, and Profolio (a Neo4j-backed,
graph-native architecture with persistent enterprise memory) — for a
Commercial Vehicle Manufacturing research-agent use case.

Ground the directional assumptions in these published findings (do not
claim the generated rows ARE these studies' data — only that the ranges
are informed by them):
- Microsoft Research GraphRAG (arXiv:2404.16130): graph retrieval wins
  70-80% of head-to-head comparisons on global/multi-hop queries.
- BenchmarkQED / LazyGraphRAG (Microsoft Research blog): large indexing-
  cost reduction while maintaining win rate.
- arXiv:2502.11371 (RAG vs GraphRAG systematic evaluation): plain RAG
  stronger on inference/summarization queries; GraphRAG stronger on
  comparison/temporal multi-hop queries.
- GraphRAG-Bench / Han et al. 2025 (ICLR 2026, openreview i9q9xDMjG7):
  graph retrieval can underperform plain RAG on simple/time-sensitive
  factual queries (13.4% accuracy drop reported) and add 2.3x latency
  for a 4.5% multi-hop gain.
- arXiv:2606.00062 (financial sentiment case study): graph retrieval
  latency was 22.6% higher in that pipeline, with lower variance.
- Neo4j GraphRAG manifesto blog: ~1/3 fewer tokens at equivalent-or-
  better latency in a RobustQA benchmark.
- Neo4j Agent Memory docs: graph-native memory (conversations, entities,
  reasoning) enables millisecond multi-hop traversal.

Explicitly include both the favorable and unfavorable findings above as
noise/variance so the dataset isn't one-sidedly pro-graph. Use Normal,
Poisson, log-normal, and random-walk distributions (not uniform random)
per metric type. Simulate repeated enterprise queries where knowledge
reuse and latency improve over repeats for graph-based architectures
but stay flat for Deep Research. Output as 7 CSVs: architecture_metrics
(250 rows), repeated_queries (500 rows), knowledge_graph_stats (250),
entity_relationships (600), research_sources (250), reasoning_quality
(250), enterprise_impact (250), with the exact columns [reuse the column
list from the original brief]. State clearly in output that this is a
simulated dataset informed by, but not sourced from, the cited literature.
```

---

## 7. Intended use / limitation

Use this workbook for dashboard prototyping and narrative-structure testing. Do not present the row-level figures as measured results from a real deployed system, a client engagement, or the cited papers themselves — the citations above ground the direction and rough magnitude of the trends, not the individual data points.
