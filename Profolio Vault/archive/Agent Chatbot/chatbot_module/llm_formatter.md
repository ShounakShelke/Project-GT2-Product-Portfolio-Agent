# llm_formatter.py

**Path:** `archive\Agent Chatbot\chatbot_module\llm_formatter.py`

## Imports
- `os`
- `re`
- `json`
- `datetime`
- `zoneinfo`
- `openai`
- `config`
- `dbruntime.databricks_repl_context`

## Classes

## Functions
- `_build_context_block`
- `_build_citation_list`
- `_get_databricks_client`
- `format_detailed_catalog`
- `format_upcoming_models`
- `format_segment_comparison`

## Source Code
```python
"""
Product Portfolio Agent — LLM Formatter
==================================================
Handles LLM-based formatting of search context into structured
product portfolio content.
Uses Databricks Foundation Model API with Claude.

Three formatting functions:
    format_detailed_catalog     → Subsection 1: JSON product catalog table
    format_upcoming_models      → Subsection 3: New models text with citations
    format_segment_comparison   → Subsection 5: Segment-wise comparison with TMCV

Plus shared helpers:
    _build_context_block        → Format search results for LLM prompt
    _build_citation_list        → Build structured citation list
    _get_databricks_client      → Initialize OpenAI client for Databricks
"""

import os
import re
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from openai import OpenAI

from config import (
    LLM_MODEL,
    LLM_MAX_TOKENS,
    LLM_TEMPERATURE,
    logger,
)


# ──────────────────────────────────────────────
# Context & Citation Builders
# ──────────────────────────────────────────────

def _build_context_block(search_results: list[dict]) -> str:
    """Format search results into a numbered context block for the LLM."""
    if not search_results:
        return "No search results available."

    lines = []
    for i, r in enumerate(search_results, 1):
        title = r.get("title", "Untitled")
        url = r.get("url", "")
        content = r.get("content", "")
        src_tag = f" [{r.get('source', '?')}]" if r.get("source") else ""
        if len(content) > 1500:
            content = content[:1500] + "..."
        lines.append(
            f"[Source {i}] {title}{src_tag}\n"
            f"URL: {url}\n"
            f"Content: {content}"
        )

    return "\n\n".join(lines)


def _build_citation_list(search_results: list[dict]) -> list[dict]:
    """Build a structured citation list from search results."""
    return [
        {
            "number": i,
            "url": r.get("url", ""),
            "title": r.get("title", "Untitled"),
        }
        for i, r in enumerate(search_results, 1)
    ]


# ──────────────────────────────────────────────
# Databricks LLM Client
# ──────────────────────────────────────────────

def _get_databricks_client() -> OpenAI:
    """Initialize OpenAI client for Databricks Foundation Model API."""
    workspace_host = os.environ.get("DATABRICKS_HOST", "").rstrip("/")
    token = os.environ.get("DATABRICKS_TOKEN", "")

    if not workspace_host or not token:
        try:
            from dbruntime.databricks_repl_context import get_context
            ctx = get_context()
            workspace_host = f"https://{ctx.browserHostName}"
            token = ctx.apiToken
        except Exception:
            raise RuntimeError(
                "Cannot determine Databricks workspace host. "
                "Set DATABRICKS_HOST and DATABRICKS_TOKEN environment variables."
            )

    return OpenAI(
        api_key=token,
        base_url=f"{workspace_host}/serving-endpoints",
    )


# ══════════════════════════════════════════════
# Subsection 1: Detailed Catalog (JSON format)
# ══════════════════════════════════════════════

CATALOG_PROMPT = """\
Extract a detailed product catalog for {company_name} from the provided search context.

Organize the catalog SEGMENT WISE. The segments are:
- SCV (Small Commercial Vehicle)
- LCV (Light Commercial Vehicle)
- IMCV / MCV (Intermediate / Medium Commercial Vehicle)
- HCV (Heavy Commercial Vehicle)
- Vans & Buses

For EACH segment, list ALL known models/products with the following columns:
- name: Model name (e.g., "Tata Ace Gold Petrol")
- application: Primary use case (e.g., "Last mile delivery", "Haulage", "Tipper", "City bus")
- price: Ex-showroom price range in ₹ Lakhs (e.g., "₹6.30L - ₹7.50L" or "N/A")
- payload: Payload capacity in kg or tonnes (e.g., "750 kg" or "25 T")
- gvw: Gross Vehicle Weight (e.g., "3,500 kg" or "49 T")
- passengers: Number of passengers (for buses/vans; "N/A" for trucks)
- range: Range in km for EVs (e.g., "150 km") or fuel type for ICE (e.g., "Diesel/CNG")

Return ONLY a valid JSON object (no markdown fences, no explanation) in this exact format:
{{
  "company_name": "{company_name}",
  "segments": [
    {{
      "segment_name": "SCV",
      "products": [
        {{
          "name": "Model Name",
          "application": "Last mile delivery",
          "price": "₹X.XXL - ₹X.XXL",
          "payload": "XXX kg",
          "gvw": "X,XXX kg",
          "passengers": "N/A",
          "range": "Diesel"
        }}
      ]
    }}
  ]
}}

Rules:
- Include ALL known models from the search results
- If a segment has no products for this company, include the segment with an empty products array
- Use "N/A" for unknown values rather than omitting fields
- Prices in ₹ Lakhs, payload in kg or tonnes
- For EVs, range = battery range in km; for ICE, range = fuel type (Diesel/CNG/Petrol)
- Cite source numbers in a separate "source_refs" field per product if available
- Be comprehensive — include as many models as the search data provides

SEARCH CONTEXT:
{context}"""


def format_detailed_catalog(
    company_name: str,
    search_results: list[dict],
) -> tuple[str, list[dict]]:
    """
    Format search results into a structured JSON product catalog.

    Returns:
        (catalog_json_string, citations)
    """
    context = _build_context_block(search_results)
    citations = _build_citation_list(search_results)

    prompt = CATALOG_PROMPT.format(
        company_name=company_name,
        context=context,
    )

    try:
        client = _get_databricks_client()
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a commercial vehicle product data extraction specialist. "
                        "Extract structured product catalog information from web search results. "
                        "Return ONLY valid JSON, no markdown, no explanation."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=LLM_MAX_TOKENS,
            temperature=0.1,
        )
        raw_output = response.choices[0].message.content
        if isinstance(raw_output, list):
            raw_output = "\n".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in raw_output
            )
        raw_output = raw_output.strip()

        # Strip markdown fences if present
        if raw_output.startswith("```"):
            raw_output = re.sub(r"^```(?:json)?\s*\n?", "", raw_output)
            raw_output = re.sub(r"\n?```\s*$", "", raw_output)

        # Validate JSON
        catalog = json.loads(raw_output)

        if "segments" in catalog:
            logger.info("  Catalog formatted: %d segments", len(catalog["segments"]))
            return json.dumps(catalog, ensure_ascii=False, indent=2), citations
        else:
            logger.warning("  Catalog: Invalid JSON structure (no 'segments' key)")
            return raw_output, citations

    except json.JSONDecodeError as e:
        logger.warning("  Catalog: Failed to parse JSON — %s", e)
        return raw_output, citations
    except Exception as e:
        logger.error("  Catalog: LLM call failed — %s", e)
        raise


# ══════════════════════════════════════════════
# Subsection 3: Upcoming New Models
# ══════════════════════════════════════════════

UPCOMING_MODELS_PROMPT = """\
Extract upcoming new commercial vehicle models planned by {company_name} from the search context.

Rules:
- List ALL upcoming / recently announced models found in the search context
- Each bullet MUST start directly with the model name — do NOT prefix with "Upcoming model:" or any label
- Each bullet MUST follow this exact format:
  - <Model Name>, <brief description and segment>, <tentative launch date or timeline>. [n]
- Citations [n] are mandatory — n = source number from the search results
- Include the vehicle segment (SCV, LCV, MCV, HCV, Bus, EV, etc.)
- Include tentative launch date or timeline (e.g., "Q2 2026", "H2 2025", "launched March 2025")
- Maximum 3-5 bullet points
- If a model was just launched recently (2025), include it with the actual launch date

Output format (plain text, no headers):
- <Model Name>, <description>, <date/timeline>. [n]
- <Model Name>, <description>, <date/timeline>. [n]

SEARCH CONTEXT:
{context}"""


def format_upcoming_models(
    company_name: str,
    search_results: list[dict],
) -> tuple[str, list[dict]]:
    """
    Format search results into upcoming new models text with citations.

    Returns:
        (models_text, citations)
    """
    IST = ZoneInfo("Asia/Kolkata")
    current_date = datetime.now(IST).strftime("%B %d, %Y")

    context = _build_context_block(search_results)
    citations = _build_citation_list(search_results)

    prompt = UPCOMING_MODELS_PROMPT.format(
        company_name=company_name,
        context=context,
    )

    try:
        client = _get_databricks_client()
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"TODAY'S DATE: {current_date}. "
                        f"You are a commercial vehicle industry analyst. "
                        f"Extract upcoming model launch information from search results. "
                        f"Output ONLY the bullet-point list, no headers or explanations. "
                        f"Start each bullet directly with the model name — never prefix with "
                        f"'Upcoming model:' or similar labels."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=1024,
            temperature=LLM_TEMPERATURE,
        )
        raw_output = response.choices[0].message.content
        if isinstance(raw_output, list):
            raw_output = "\n".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in raw_output
            )

        text = raw_output.strip()

        # Post-process: strip any residual "Upcoming model:" prefix the LLM may add
        text = re.sub(
            r"^(- )Upcoming model:\s*",
            r"\1",
            text,
            flags=re.MULTILINE | re.IGNORECASE,
        )

        logger.info("  Upcoming models formatted: %d chars", len(text))
        return text, citations

    except Exception as e:
        logger.error("  Upcoming models: LLM call failed — %s", e)
        raise


# ══════════════════════════════════════════════
# Subsection 5: Segment-wise Comparison with TMCV
# ══════════════════════════════════════════════

SEGMENT_COMPARISON_PROMPT = """\
Create a segment-wise comparative assessment of {company_name} vs Tata Motors Commercial Vehicles (TMCV).

Segments to cover:
1. LCV (Light Commercial Vehicle)
2. IMCV_MCV (Intermediate / Medium Commercial Vehicle)
3. HCV (Heavy Commercial Vehicle)
4. Vans_and_Buses

For EACH segment, provide EXACTLY:
- 2 Strengths of {company_name} over TMCV
- 2 Weaknesses of {company_name} vs TMCV

COMPARISON DIMENSIONS — Each of the 4 points per segment MUST cover a DIFFERENT dimension from this list:
  A. Product range & variants (breadth/depth of models, body options, fuel/powertrain choices)
  B. Market expansion & geographic reach (new regions, dealer network, rural vs urban penetration)
  C. Government orders & institutional backing (state transport tenders, defence contracts, municipal fleet orders)
  D. Technology & innovation (EV/alternative fuel leadership, connected vehicle features, safety tech, BS-VI+ compliance)
  E. Price competitiveness & total cost of ownership (acquisition price, resale value, maintenance costs, fuel efficiency)
  F. Specifications & performance (payload, GVW, gradeability, turning radius, driver comfort)
  G. After-sales & service network (service centres, parts availability, warranty, uptime guarantee)
  H. Brand perception & customer trust (fleet operator preference, reliability reputation, awards/recognition)

CRITICAL RULES FOR QUALITY:
- Every point MUST be a DIRECT head-to-head comparison mentioning BOTH {company_name} AND TMCV in the SAME sentence.
  BAD:  "{company_name} achieved 30% growth in LCV volumes." (only mentions one company)
  BAD:  "TMCV holds 33% market share." (only mentions one company)
  GOOD: "{company_name}'s Dost Plus offers 1500 kg payload at ₹7.75L vs TMCV's Tata Ace Gold at ₹6.35L with 750 kg payload — higher capacity but at a price premium." (compares both directly)
  GOOD: "{company_name} has secured 1,500 electric bus orders from state transport undertakings vs TMCV's 3,200 e-bus orders, trailing in government fleet electrification tenders." (explicit comparative)

- DO NOT focus all points on sales volume, revenue, or market share alone. Spread across the dimensions above.

- NO REDUNDANCY: Each bullet point must convey a UNIQUE insight. Before writing a point, ensure it does not repeat
  the same fact, metric, or theme already covered in another bullet — whether within the same segment or across segments.
  If two points would say essentially the same thing (e.g., both about market share, both about the same product spec),
  REPLACE one with a point from a different dimension.

- Prefer PRODUCT-LEVEL comparisons where possible:
  Name specific models from BOTH companies (e.g., "AVTR 4220 vs Tata Prima", "Dost vs Tata Ace", "Switch e-bus vs Tata Starbus EV")
  Compare specific specs: price, payload, GVW, fuel efficiency, range, features

- Use NUMERICAL data where available: price ₹, payload kg, fleet orders count, service centres count, range km, fuel efficiency km/l

- Every bullet MUST end with citation [n] where n = source number from search context

- Format EXACTLY as shown below (no headers, no extra text)

Output format (plain text ONLY, follow this exactly):
- LCV Strength: <direct comparison — dimension A/B/C/D/E/F/G/H>. [n]
- LCV Strength: <direct comparison — DIFFERENT dimension>. [n]
- LCV Weakness: <direct comparison — DIFFERENT dimension>. [n]
- LCV Weakness: <direct comparison — DIFFERENT dimension>. [n]

- IMCV_MCV Strength: <direct comparison>. [n]
- IMCV_MCV Strength: <direct comparison>. [n]
- IMCV_MCV Weakness: <direct comparison>. [n]
- IMCV_MCV Weakness: <direct comparison>. [n]

- HCV Strength: <direct comparison>. [n]
- HCV Strength: <direct comparison>. [n]
- HCV Weakness: <direct comparison>. [n]
- HCV Weakness: <direct comparison>. [n]

- Vans_and_Buses Strength: <direct comparison>. [n]
- Vans_and_Buses Strength: <direct comparison>. [n]
- Vans_and_Buses Weakness: <direct comparison>. [n]
- Vans_and_Buses Weakness: <direct comparison>. [n]

If {company_name} does NOT operate in a segment, output ONLY a single line for that entire segment:
- <Segment>: NA
Do NOT repeat Strength/Weakness lines for non-applicable segments.
Example: if {company_name} has no HCV products, output just:
- HCV: NA

SEARCH CONTEXT:
{context}"""


def format_segment_comparison(
    company_name: str,
    search_results: list[dict],
) -> tuple[str, list[dict]]:
    """
    Format search results into segment-wise comparison text with citations.

    Returns:
        (comparison_text, citations)
    """
    IST = ZoneInfo("Asia/Kolkata")
    current_date = datetime.now(IST).strftime("%B %d, %Y")

    context = _build_context_block(search_results)
    citations = _build_citation_list(search_results)

    prompt = SEGMENT_COMPARISON_PROMPT.format(
        company_name=company_name,
        context=context,
    )

    try:
        client = _get_databricks_client()
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"TODAY'S DATE: {current_date}. "
                        f"You are a senior strategy consultant specializing in the Indian "
                        f"Commercial Vehicle industry. Provide a comparative assessment "
                        f"of {company_name} vs Tata Motors CV (TMCV). "
                        f"Output ONLY the bullet-point comparison, no headers or explanations. "
                        f"CRITICAL: Every single bullet point must be a DIRECT head-to-head "
                        f"comparison that mentions BOTH {company_name} AND TMCV in the same "
                        f"sentence with specific numbers or facts. "
                        f"Cover DIVERSE dimensions — product range, market expansion, government "
                        f"orders, technology, price, specifications, after-sales, brand perception. "
                        f"DO NOT concentrate all points on sales volume, revenue, or market share. "
                        f"NO REDUNDANCY: every bullet must convey a unique insight — never repeat "
                        f"the same fact, metric, or theme across bullets. "
                        f"Name specific vehicle models from both companies whenever possible. "
                        f"For segments where {company_name} does not operate, output just "
                        f"'- <Segment>: NA' as a single line — do NOT expand into multiple "
                        f"Strength/Weakness lines."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=2048,
            temperature=LLM_TEMPERATURE,
        )
        raw_output = response.choices[0].message.content
        if isinstance(raw_output, list):
            raw_output = "\n".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in raw_output
            )

        text = raw_output.strip()
        logger.info("  Segment comparison formatted: %d chars", len(text))
        return text, citations

    except Exception as e:
        logger.error("  Segment comparison: LLM call failed — %s", e)
        raise

```
