# Retrieval Architecture

DRAF retrieval is hybrid and diagnostic-friendly.

## Retrieval Order

```text
Structured Retrieval
  -> Exact Model-Code Retrieval
  -> Knowledge Graph Retrieval
  -> Vector Retrieval
  -> Context Assembly
  -> Research Generation
```

The implementation is in:

```text
backend/app/retrieval/hybrid_retrieval.py
```

## Retrieval Sources

- Seed/fallback product records for Volvo, Scania, and Tata.
- Official evidence bootstrap documents for Ashok Leyland and Daimler India/BharatBenz.
- Query-time documents discovered through the registry evidence layer.
- Vector-indexed raw document text.
- Knowledge graph context derived from extracted products.

## Retrieval Diagnostics

Every query response now includes:

```text
retrievalDiagnostics.structuredResultsFound
retrievalDiagnostics.exactResultsFound
retrievalDiagnostics.vectorResultsFound
retrievalDiagnostics.graphResultsFound
retrievalDiagnostics.sourceCount
retrievalDiagnostics.productCount
```

Standalone diagnostics endpoint:

```text
GET /admin/retrieval-diagnostics?query=Analyze Ashok Leyland commercial vehicle portfolio.
```

Example current Ashok Leyland diagnostic:

```text
sourceCount: 3
productCount: 6
vectorResultsFound: 3
graphResultsFound: 20
```

## Supported Questions

- Exact model-code questions such as `5530.S`, `E.55S`, and `45R`.
- Product profile questions.
- OEM portfolio questions.
- Multi-OEM comparisons.
- Procurement recommendations.
- Fleet-planning questions.
- Strategy and market-positioning questions.

## Catalog Dependency Status

`backend/app/services/catalog.py` remains fallback demo data. It should not be treated as the final product intelligence source. Primary growth should come from ingestion, structured storage, vector retrieval, and graph relationships.
