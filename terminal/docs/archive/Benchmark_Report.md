# Benchmark Report
**Generated:** 2026-07-06T13:12:28.828629+00:00
**Questions Evaluated:** 5

## Summary Metrics

| Metric | Value |
|--------|-------|
| Average Latency | 72522ms |
| Entity Extraction Accuracy | 40% |
| Retrieval Quality (keyword coverage) | 0% |
| Citation Coverage | 0% |
| Hallucination Rate | 0% |
| LLM Usage Rate | 0% |
| Cache Hit Rate | 20% |
| Success Rate | 100% |

## Per-Question Results

| ID | Question | Latency | Entity Acc | Retrieval | Hallucinated | Citations | LLM | Status |
|----|----------|---------|------------|-----------|--------------|-----------|-----|--------|
| BQ-01 | What is the payload capacity of Altigreen neEV?… | 74666ms | 0% | 0% | NO ✓ | 0% | NO | OK |
| BQ-02 | Compare Tata Ace Gold vs Mahindra Treo Zor for las… | 4ms | 0% | 0% | NO ✓ | 0% | NO | OK |
| BQ-03 | Which electric commercial vehicle has the highest … | 62476ms | 100% | 0% | NO ✓ | 0% | NO | OK |
| BQ-04 | What are the battery capacity and motor specificat… | 158185ms | 0% | 0% | NO ✓ | 0% | NO | OK |
| BQ-05 | Recommend a vehicle for cold chain logistics with … | 67278ms | 100% | 0% | NO ✓ | 0% | NO | OK |

## Detailed Responses

### [BQ-01] What is the payload capacity of Altigreen neEV?
**Description:** Specific OEM vehicle specification lookup
**Latency:** 74666.4ms | **Status:** OK

**Response Preview:**
```
Insufficient evidence.
```

**Entity Extraction:** {'OEM': {'expected': ['ALTIGREEN'], 'extracted': [], 'hits': []}}
**Retrieval Hits:** []
**Missing Keywords:** ['payload', 'kg', 'altigreen', 'neev']

### [BQ-02] Compare Tata Ace Gold vs Mahindra Treo Zor for last-mile delivery
**Description:** Multi-OEM comparison query
**Latency:** 3.5ms | **Status:** OK

**Response Preview:**
```
Please specify at least two vehicles to compare.
```

**Entity Extraction:** {'OEM': {'expected': ['TATA', 'MAHINDRA'], 'extracted': [], 'hits': []}}
**Retrieval Hits:** []
**Missing Keywords:** ['comparison', 'payload', 'tata', 'mahindra']

### [BQ-03] Which electric commercial vehicle has the highest range under 1 tonne payload?
**Description:** Cross-OEM recommendation with constraint
**Latency:** 62476.3ms | **Status:** OK

**Response Preview:**
```
Insufficient evidence.
```

**Entity Extraction:** {}
**Retrieval Hits:** []
**Missing Keywords:** ['range', 'km', 'electric', 'payload']

### [BQ-04] What are the battery capacity and motor specifications of the Switch EiV 12?
**Description:** Multi-attribute technical spec query
**Latency:** 158184.6ms | **Status:** OK

**Response Preview:**
```
Insufficient evidence.
```

**Entity Extraction:** {'OEM': {'expected': ['SWITCH'], 'extracted': [], 'hits': []}}
**Retrieval Hits:** []
**Missing Keywords:** ['battery', 'kwh', 'motor', 'switch']

### [BQ-05] Recommend a vehicle for cold chain logistics with 2 tonne payload and 150 km range
**Description:** Constraint-based recommendation query
**Latency:** 67278.5ms | **Status:** OK

**Response Preview:**
```
Insufficient evidence.
```

**Entity Extraction:** {}
**Retrieval Hits:** []
**Missing Keywords:** ['recommend', 'payload', 'range', 'cold chain']
