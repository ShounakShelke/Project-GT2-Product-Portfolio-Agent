# Retrieval Architecture

DRAF retrieval is hybrid:

```text
Structured Retrieval
  -> Exact Model-Code Search
  -> Knowledge Graph Retrieval
  -> Vector Retrieval
  -> RAG Context Assembly
```

The current implementation wires this through `HybridRetrievalService`.

Supported query types:

- model numbers
- product names
- semantic questions
- comparisons
- recommendations
- fleet queries
- strategy queries
