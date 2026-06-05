# Research Strategy

## Goal

The current research goal is to reduce false negatives in commercial-vehicle technical answers. The system should not say a metric is unavailable simply because it was hidden in a PDF table, dynamic tab, brochure, or spec sheet.

## Supported OEMs

- Volvo Trucks
- Scania
- Tata Motors Commercial Vehicles

## Current App Knowledge Layer

The app uses an official-source-backed seeded catalog:

```text
backend/app/services/catalog.py
```

This catalog contains current local facts for demo/runtime answers. Volvo FM Electric now includes source-backed range, battery capacity, GCW/GTW, charging, and usable battery energy rather than rejected placeholders.

## Grounded Dynamic Answer Policy

The final generated answer should be flexible in shape while staying grounded in retrieved context.

- Simple factual answers can be short, usually up to 4-5 sentences.
- Complex questions can produce long answers, detailed analysis, tables, and multi-section explanations.
- The agent has no artificial answer-length limit for valid commercial-vehicle research questions.
- Comparisons should usually be Markdown tables.
- Technical specification answers can use bullets or tables.
- Strategy/procurement/market questions can use paragraphs, ranked lists, and summary tables.
- Missing values use: `That information was not found in the verified sources reviewed.`
- Out-of-scope questions use: `That information was not found in the verified sources reviewed.`
- The agent must not duplicate the same answer block.
- The agent must not fill missing data from internal model memory.

## High-Accuracy RAG Pipeline

The new high-accuracy pipeline is implemented in:

```text
backend/scripts/high_accuracy_rag_pipeline.py
```

Config:

```text
backend/rag_pipeline.config.example.json
```

### Stage 1: Deep Scraping and PDF Ingestion

Purpose:

- Avoid relying on superficial HTML landing pages.
- Crawl official OEM domains.
- Download official PDFs, brochures, product notes, and spec sheets.

Features:

- Official domain allowlist.
- Model-specific scraping with `--model`.
- Manual official PDF URLs with `--pdf-url`.
- Optional Bing Search API for `filetype:pdf site:...`.
- Failed downloads are captured with status and error.

### Stage 2: Vision/Table-Preserving Parsing

Purpose:

- Avoid random text chunking that destroys tables.
- Keep row/column relationships where possible.

Parser order:

1. `unstructured.partition.pdf` with `strategy="hi_res"` and table extraction when installed.
2. PyMuPDF layout fallback.

Parsed output is stored as blocks:

- page number
- block type
- model hint
- text
- table JSON when available

### Stage 3: JSON Pre-Extraction

Purpose:

- Do not push messy PDF text directly into retrieval.
- Convert parsed content into strict structured records first.

Schema:

```text
VehicleSpec
```

Important fields:

- model
- oem
- powertrain
- power_kw
- peak_power_kw
- power_hp
- transmission
- battery_kwh
- usable_battery_kwh
- range_km
- certified_range_km
- gvw_tonnes
- gcw_tonnes
- payload_kg
- charging
- charging_power_kw
- evidence
- source_url
- confidence

Extraction order:

1. Optional OpenAI JSON extraction when `OPENAI_API_KEY` is present.
2. Rules-based fallback.

Malformed JSON is caught and falls back safely.

### Stage 4: Hybrid Retrieval

Purpose:

- Prevent exact model codes from being missed by vector search.
- Combine exact keyword matching and semantic search.

Retrievers:

- Custom BM25 for exact strings like `E.55S`, `45R`, `5530.S`.
- Dense local embeddings for semantic queries.
- Reciprocal Rank Fusion for final ranking.

## Why This Reduces False Negatives

- PDF-first ingestion finds deeper official technical documents.
- Table-preserving parsing keeps labels and values connected.
- JSON pre-extraction stores clean key-value facts before retrieval.
- BM25 catches exact model names and alphanumeric codes.
- RRF prevents vector-only retrieval from selecting semantically similar but wrong products.
