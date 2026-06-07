# Evaluation Framework

DRAF should be evaluated as a research platform, not only as a product lookup demo.

## Current Automated Coverage

The backend suite currently verifies:

- 34-OEM registry loading.
- `/health` DRAF branding and scope.
- `/manufacturers` config-driven OEM list.
- `/admin/oem-coverage`.
- `/admin/discovery-status`.
- `/admin/discovery-plan`.
- `/admin/ingestion-schedule`.
- `/admin/run-ingestion`.
- `/admin/retrieval-diagnostics`.
- Volvo/Scania/Tata demo answers.
- Ashok Leyland portfolio evidence extraction.
- Multi-OEM procurement coverage.
- Trust capping for incomplete coverage.
- Exact model-code retrieval.
- Knowledge graph relationships.
- Ingestion provenance and change detection.

Latest local backend result:

```text
27 passed
```

## Metrics

- Answer correctness.
- Source accuracy.
- Hallucination rate.
- Retrieval precision.
- Retrieval recall.
- OEM coverage completeness.
- Product extraction completeness.
- Trust score quality.
- Comparison quality.
- Recommendation quality.
- Strategy-analysis quality.

## Minimum Benchmark Scenarios

- Verified seed product profile: Volvo FM Electric.
- Exact model-code retrieval: `5530.S`, `E.55S`, `45R`.
- Official evidence bootstrap portfolio: Ashok Leyland.
- Daimler India/BharatBenz portfolio.
- Multi-OEM procurement recommendation across Volvo, Scania, Tata, Ashok Leyland, and Daimler India.
- Out-of-scope passenger vehicle query such as Tata Nano.
- Source validation answer.
- Trustability answer.
- Retrieval diagnostics for a failing query.
- Coverage dashboard status for all 34 OEMs.

## Success Criteria

A newly discovered official source should progress through:

```text
Discovered
  -> Ingested
  -> Extracted
  -> Retrievable
  -> Research Ready
```

DRAF should never silently answer from only a subset of requested OEMs without coverage and trust penalties.
