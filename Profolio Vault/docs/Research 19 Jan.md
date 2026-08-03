# Research 19 Jan.md

**Path:** `docs\Research 19 Jan.md`

# Research 19 Jan — Enhanced 6-Tier Recovery (Tavily) + Strict Vehicle Field Validation

## 1) What changed
This update introduced and documented a **6-tier (with Tier 5.5) recovery approach** used during commercial-vehicle portfolio generation and missing-field recovery.

Key functional additions:
- **Implemented Enhanced 6-Tier Recovery Pipeline with Tavily based web search for intelligent missing-field recovery**
- **Introduced strict validation and recovery logic for Payload, GVW, Range, and passenger configurations**
- **Implemented Tavily based semantic search recovery with field-specific parsing**

- **Lazy Placeholder Blacklist**
  - A hard blacklist of placeholder-like values (e.g., “Specification available”, “N/A”, “Contact dealer”, “On request”).
  - Any attribute matching these placeholders is treated as *missing* and wiped before downstream recovery/reporting.
- **BEV Range Numeric Enforcement**
  - For Battery Electric Vehicles (BEV), the pipeline ensures **Range** contains **numeric digits**.
  - If Range has no numeric value (e.g., “Range varies by load”), it re-prompts the Tier-5 LLM with a **numeric-km constraint** and rejects non-numeric output.

## 2) Purpose (why this exists in the project)
Commercial-vehicle portfolios must be **procurement-ready**: fields such as **Payload, GVW, Range, Passengers, and Price** need to be reliable and consistently formatted.

Historically, portfolio generation can fail or degrade when:
- OEMs don’t publish complete specs on the same page
- Web pages return placeholders rather than numeric values
- LLMs output qualitative text (e.g., “varies”, “available on request”) instead of usable numbers
- Recovery tries to treat placeholders as valid data

This change makes the system better at:
- **recovering missing values** through an additional web-search tier (Tier 5.5)
- **preventing placeholder contamination** (lazy placeholders are wiped)
- **enforcing procurement-grade numeric fields** (BEV Range gate)

## 3) How it works (implementation details)

### 3.1 Recovery tier hierarchy (core concept)
The pipeline implements a tiered fallback chain:

- **Tier 1:** Official OEM sources (specifications, datasheets, catalogs)
- **Tier 2:** Government portals (Vahan, MoRTH, ICAT, ARAI)
- **Tier 3:** Commercial vehicle sites (e.g., Truck Junction / CardekhoTrucks / 91Trucks)
- **Tier 4:** Dealer / distributor catalogs and fleet documents
- **Tier 5:** Batched LLM inference (Gemini + validation)
- **Tier 5.5:** **Web search recovery with Tavily** and semantic parsing
- **Tier 6:** Industry defaults / heuristics (last resort)

### 3.2 Tavily-powered Tier 5.5 (web search recovery)
Code location:
- `backend/app/services/recovery/enhanced_pipeline.py`

Behavior:
- Builds **field-specific search queries** for missing fields (Price, Payload, Range, Passengers, GVW, Application).
- Executes searches via Tavily in `_tavily_search()`:
  - Web search endpoint: `https://api.tavily.com/search`
- Extracts values using:
  - `_extract_value_from_search()` / `_parse_field_value()`
  - Field-specific regex patterns stored in `EXTRACTION_PATTERNS`

### 3.3 Lazy placeholder wipe (prevent “fake completeness”)
Code location:
- `backend/app/services/recovery/enhanced_pipeline.py`

Behavior:
- Normalizes each product attribute value (case-insensitive, trimmed).
- If it matches any entry (or contains a long placeholder substring), it:
  - sets `fact.value = "REJECT"`
  - sets `evidence_weight = 0`
  - sets `confidence = 0`

Effect:
- Downstream logic correctly treats these values as **missing**, so TieredRecovery can try real recovery instead of trusting placeholders.

### 3.4 BEV Range numeric gate (procurement-ready enforcement)
Code location:
- `backend/app/services/recovery/enhanced_pipeline.py`

Behavior:
- Detects BEV using tokens in the product metadata (`_is_bev()`).
- If `Range` exists but contains **no digits**, it triggers `_llm_numeric_range_recovery()`:
  - re-prompts the Tier-5 LLM with strict instructions to return numeric **km** output
- If the LLM still can’t produce a numeric digit value:
  - the range field is wiped to `"REJECT"` to avoid qualitative non-procurement text.

## 4) Why this improves the project
These changes make the pipeline more robust and procurement-aligned by:
- **Increasing field completion rate**:
  - Tier 5.5 expands recovery capability beyond static sources.
- **Reducing incorrect “placeholder” outputs**:
  - Lazy placeholder wipe prevents the system from reporting unusable placeholders as if they were real evidence.
- **Improving numerical correctness** for critical procurement fields:
  - BEV Range is enforced to be numeric (and expressed in km).
- **Making recovery more explainable and controllable**:
  - Tier separation + regex extraction means recovered values are traceable to recovery method and parsing logic.
- **Minimizing downstream portfolio failures**:
  - Placeholder contamination and non-numeric fields are eliminated earlier in the chain.

## 5) Code references (where to look)
Primary implementation:
- `backend/app/services/recovery/enhanced_pipeline.py`
  - Tier 5.5 Tavily integration: `_tavily_search()`
  - Search batching: `_execute_batch_searches()`
  - Parsing/extraction: `_apply_search_results()`, `_extract_value_from_search()`, `_parse_field_value()`
  - Placeholder wipe: `_wipe_lazy_placeholders()`
  - BEV numeric enforcement: `_enforce_bev_range_numeric()`, `_llm_numeric_range_recovery()`

Changelog reference:
- `docs/CHANGELOG_DYNAMIC_OEM.md` (Phase 10.2 bullets)

## 6) Verification / testing notes
- In this environment, changes were documented and inspected via **code-path verification**.
- No automated runtime integration tests were executed during the documentation work for this update.
- The verification focused on confirming that:
  - Tier 5.5 Tavily search is actually called
  - Placeholder wipe logic is applied before recovery completion
  - BEV Range enforcement re-prompts and rejects non-numeric outputs
