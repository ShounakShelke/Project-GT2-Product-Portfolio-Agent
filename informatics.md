# Informatics and Design Rationale

## Core Problem

Commercial-vehicle specifications often live in brochures, spec sheets, product notes, and PDF tables. A shallow scraper or vector-only RAG system can miss values that are present in official documents, causing omission hallucinations such as false missing-data responses.

Project MAC26i addresses this in two layers:

1. A deterministic app pipeline for current demo/runtime answers.
2. A high-accuracy PDF-first RAG pipeline for durable extraction and retrieval.

## Why The Answer Layer Is Dynamic But Grounded

The answer body should feel like a capable analyst, not a rigid template. Some questions deserve a short response; others deserve a long analysis with tables, bullets, and structured sections.

Allowed answer shapes:

- short factual answers up to 4-5 sentences
- long product profiles
- comparison tables
- procurement recommendations
- strategy analysis
- bullet lists
- mixed table plus prose answers

Guardrails:

- do not duplicate identical answer blocks
- do not invent missing specifications
- do not use internal model memory to fill absent fields
- keep sources and trustability separate from the answer body

Missing values use:

```text
That information was not found in the verified sources reviewed.
```

This keeps the generated answer clean while sources and trustability remain visible in separate UI sections.

## Why PDF-First RAG Exists

Landing pages often hide technical values in:

- dynamic tabs
- accordions
- brochure downloads
- PDF tables
- market-specific spec sheets

The high-accuracy RAG pipeline therefore starts with official PDF discovery and ingestion rather than plain webpage text.

## Why Table-Preserving Parsing Matters

Random chunking can separate:

```text
Battery Capacity
```

from:

```text
453 kWh
```

The new pipeline stores parsed layout/table blocks before retrieval so headers and values stay closer together.

## Why JSON Pre-Extraction Matters

The pipeline extracts a strict `VehicleSpec` JSON object before building retrieval units. This reduces hallucination risk because retrieval operates over clean fields, not messy raw PDF text.

Schema examples:

- `model`
- `oem`
- `power_kw`
- `battery_kwh`
- `range_km`
- `gvw_tonnes`
- `gcw_tonnes`
- `charging`
- `source_url`
- `confidence`
- `evidence`

If a field is absent, it stays `null`.

## Why Hybrid Retrieval Matters

Dense vectors are useful for semantic questions such as:

```text
What is the hauling capacity?
```

BM25 is better for exact model codes such as:

```text
E.55S
45R
5530.S
```

Project MAC26i combines both with Reciprocal Rank Fusion.

## Current Tradeoffs

- The app still uses a seeded official catalog for reliable local demo behavior.
- The high-accuracy RAG pipeline is available as a CLI pipeline and is not yet wired into the FastAPI chat endpoint.
- `unstructured[pdf]` and OpenAI extraction are optional. The system includes fallbacks so local commands can still run.
- The backend tests take longer because the streaming pipeline intentionally delays steps for UI animation.

## Current Verification

Backend:

```text
12 tests passed
```

Verified behaviors:

- dynamic comparison tables
- The standard missing-data sentence for missing/out-of-scope answers
- no meta-commentary in answers
- exact model-code retrieval test for `Tata Prima E.55S`
- RRF deduplication
- strict JSON schema accepts nulls

## Next Engineering Step

The next best upgrade is to connect `high_accuracy_rag_pipeline.py` results to the FastAPI query path so the chat can prefer local `VehicleSpec` JSON records over the seeded catalog whenever the local RAG DB contains data.
