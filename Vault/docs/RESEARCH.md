# RESEARCH.md

**Path:** `docs\RESEARCH.md`

# DRAF Research Pipeline & Stage Orchestration

DRAF (Deep Research Agent Flow) uses a 16-stage orchestrated research pipeline to process commercial vehicle intelligence queries. This document details the role of each stage, transition constraints, and query-intent handling.

## Pipeline Flow Overview

```mermaid
graph TD
    S0[0. Query Classification] --> S1[1. Research Planning]
    S1 --> S2[2. Source Discovery]
    S2 --> S3[3. Web Reading]
    S3 --> S4[4. PDF Reading]
    S4 --> S5[5. Fact Extraction]
    S5 --> S6[6. Field Recovery]
    S6 --> S7[7. Validation]
    S7 --> S8[8. Conflict Resolution]
    S8 --> S9[9. Registry Persistence]
    S9 --> S10[10. Knowledge Graph Update]
    S10 --> S11[11. Retrieval Assembly]
    S11 --> S11_5[11.5 Response Style Classification]
    S11_5 --> S12[12. Competitive Analysis]
    S12 --> S13[13. Procurement Analysis]
    S13 --> S14[14. Decision Synthesis]
    S14 --> S15[15. Report Generation]
    S15 --> S16[16. Final Answer Generation]
```

## Detailed Stage Analysis

### 0. Query Classification
* **Agent:** `QueryRouter`
* **Goal:** Classifies user query to determine QueryType (e.g. product detail, comparison, manufacturer) and extracts search terms, filters, and manufacturer hints.

### 1. Research Planning
* **Agent:** `PlannerAgent`
* **Goal:** Generates a structured `QueryPlan` containing intent facets, required sections (technical, commercial, risk, etc.), required fields, and pipeline steps.

### 2. Source Discovery
* **Agent:** `SourceDiscoveryService` + `LiveResearchService`
* **Goal:** Identifies official OEM domains, government databases (Vahan, MoRTH, ARAI, ICAT), and trusted commercial vehicle platforms. Enforces a 5-source minimum limit per evaluation.

### 3. Web Reading / 4. PDF Brochure Reading
* **Agent:** `WebReader` / `PDFReader`
* **Goal:** Downloads and processes webpage HTML and PDF files (using PyMuPDF fallbacks) to ingest raw text segments.

### 5. Fact Extraction
* **Agent:** `ExtractionAgent`
* **Goal:** Parses unstructured text into `ExtractedProduct` schemas, identifying key vehicle attributes (GVW, Payload, Price, Powertrain, Applications).

### 6. Field Recovery
* **Agent:** `MultiTierRecoveryPipeline` (`PortfolioIntelligenceService`) + `GVWRecoveryAgent` + `TieredScraperMixin`
* **Goal:** Runs application, payload, weight, passenger, and price recovery algorithms. Performs mathematical derivations (e.g. `Payload = GVW - Kerb Weight`), uses heuristics for passenger layouts, and triggers Tier 5 Batched LLM inference + live web scraping when gaps remain.

### 7. Validation
* **Agent:** `FactValidator` + `product_validation.py`
* **Goal:** Cross-validates source ownership, parses units, and strips navigation/menu pollution (About Us, Contact Us, etc.) to set validation flags.

### 8. Conflict Resolution
* **Agent:** `ConflictResolutionAgent`
* **Goal:** Resolves contradictory records for the same product using source confidence weights and effective dates. Conflicting facts are retained as auditable alternates.

### 9. Registry Persistence & 10. Knowledge Graph Update
* **Agent:** `ProductRegistryService` & `KnowledgeGraphService`
* **Goal:** Saves validated models to the SQLite database and populates the multi-node knowledge graph with entity-relationship links.

### 11. Retrieval Assembly
* **Service:** `HybridRetrievalService`
* **Goal:** Assembles the context window by combining exact-match hits, structured registry details, and boosted graph paths.

### 11.5 Response Style Classification
* **Agent:** `ResponseStyleAgent`
* **Goal:** Dynamically classifies queries into 1 of 10 response styles (e.g. FACT_QUERY, PROCUREMENT_QUERY) and shapes the subsequent generation constraints to avoid rigid report templates.

### 12. Competitive Analysis
* **Agent:** `CompetitiveAnalysisAgent`
* **Goal:** Performs market positioning checks, extracts direct competitors, and analyzes comparative advantages/disadvantages.

### 13. Procurement Analysis
* **Agent:** `ProcurementAnalysisAgent`
* **Goal:** Generates numeric operational fit, commercial fit, scalability, and risk scores. Flags missing critical values with procurement notes.

### 14. Decision Synthesis
* **Agent:** `DecisionAgent`
* **Goal:** Combines procurement axes and risk factors into a final `DecisionSummary` and calculates a Trust Score. Emits a battery-only safety guard to prevent electric vehicles with missing payload/GVW specs from being blindly recommended.

### 15. Report & 16. Final Answer Generation
* **Agent:** `ReportAgent`
* **Goal:** Builds the analyst-style Markdown/text report and generates the final natural language answer for the user.
