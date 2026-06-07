# DRAF Architecture

DRAF is built as a product intelligence research platform rather than a fixed lookup demo.

```text
User Query
  -> Query Router
  -> Research Planner
  -> Discovery Agent
  -> Reader Agent / PDF Agent
  -> Ingestion Framework
  -> Extraction Agent
  -> Validation Agent
  -> Knowledge Agent
  -> Hybrid Retrieval Layer
  -> Research Synthesis Agent
  -> Report Agent
  -> Trust Engine
  -> Frontend
```

## Runtime Agents

- Query Router detects query type, products, model codes, and configured OEMs.
- Planner Agent exposes the workflow stages.
- Discovery Agent finds verified seed sources today and is the expansion point for live discovery.
- Reader/PDF Agents normalize HTML and PDF source text into raw documents.
- Ingestion Framework creates traceable source records with provenance.
- Extraction Agent converts evidence into product records.
- Validation Agent marks facts as verified, partial, or rejected.
- Knowledge Agent builds graph entities and relationships.
- Hybrid Retrieval combines structured facts, exact model-code matches, graph context, and vector hits.
- Report Agent generates the answer and research insights.
- Trust Engine calculates score and trust details.

## Databases

Default app DB:

```text
backend/draf_local.db
```

Core durable tables include research sessions, source pages, extracted facts, trust assessments, ingestion sources, parsed content blocks, retrieval units, knowledge entities, and knowledge relationships.

## Seed Knowledge

The existing Volvo, Scania, and Tata facts are retained as bootstrap seed knowledge. They are not the final knowledge architecture. New OEMs should be discovered and ingested through the DRAF ingestion pipeline.
