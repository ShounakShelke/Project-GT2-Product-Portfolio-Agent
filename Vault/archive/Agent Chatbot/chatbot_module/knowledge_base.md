# knowledge_base.py

**Path:** `archive\Agent Chatbot\chatbot_module\knowledge_base.py`

## Imports
- `re`
- `typing`
- `config`

## Classes

## Functions
- `_check_knowledge_base`
- `_parse_sources_text`
- `_escape_sql`
- `_merge_subsection`
- `_cache_to_knowledge_base`

## Source Code
```python

"""
Product Portfolio Agent — Knowledge Base Cache Layer
================================================================
Handles reading from and writing to the cir_knowledge_base Delta table.

Primary lookup key: company_name (consistent across all agents).
company_id is still written for backward compatibility but NOT used for lookups.

6-Row Structure per company (section = 'PRODUCT PORTFOLIO'):
    Row 1: subsection = 'DETAILED CATALOG'                              → text (JSON catalog string)
    Row 2: subsection = 'MORE DETAILS WEBSITE'                          → text (company website link)
    Row 3: subsection = 'NEW MODELS PLANNED WITH TENTATIVE DATE OF LAUNCH' → text
    Row 4: subsection = 'CUSTOMER SENTIMENT ANALYSIS'                   → structured (pre-existing)
    Row 5: subsection = 'SEGMENT WISE COMPARATIVE ASSESSMENT WITH TMCV' → text
    Row 6: subsection = 'SOURCES'                                       → text

Functions:
    _check_knowledge_base      → Cache read  (all subsections) by company_name
    _parse_sources_text        → Parse stored sources back into citation dicts
    _cache_to_knowledge_base   → Cache write (MERGE upsert, up to 6 rows per company)
"""

import re
from typing import Optional

from config import (
    KNOWLEDGE_BASE_TABLE,
    KB_SECTION,
    KB_SOURCE_TYPE,
    KB_SOURCE_NAME,
    KB_UPDATE_FREQUENCY,
    KB_CONFIDENCE_SCORE,
    logger,
    _get_spark,
)


# Subsection constants
_SUB_CATALOG = "DETAILED CATALOG"
_SUB_WEBSITE = "MORE DETAILS WEBSITE"
_SUB_NEW_MODELS = "NEW MODELS PLANNED WITH TENTATIVE DATE OF LAUNCH"
_SUB_SENTIMENT = "CUSTOMER SENTIMENT ANALYSIS"
_SUB_COMPARISON = "SEGMENT WISE COMPARATIVE ASSESSMENT WITH TMCV"
_SUB_SOURCES = "SOURCES"


# ──────────────────────────────────────────────
# Cache Read
# ──────────────────────────────────────────────

def _check_knowledge_base(company_name: str) -> Optional[dict]:
    """
    Check if product portfolio analysis already exists in cir_knowledge_base.

    Uses company_name as the lookup key with case-insensitive matching
    (UPPER on both sides).

    Returns dict on cache hit (key subsections present):
        {
            "detailed_catalog": str or None,
            "more_details_website": str or None,
            "upcoming_new_models": str or None,
            "customer_sentiment": str or None,
            "segment_comparison": str or None,
            "sources": str or None,
        }
    Returns None on cache miss (no data or missing critical subsections).
    """
    try:
        spark = _get_spark()
        safe_name = company_name.replace("'", "\\'")
        df = spark.sql(f"""
            SELECT subsection, content
            FROM {KNOWLEDGE_BASE_TABLE}
            WHERE UPPER(company_name) = UPPER('{safe_name}')
              AND section = '{KB_SECTION}'
              AND is_active = true
            ORDER BY version DESC, updated_at DESC
        """)
        rows = df.collect()

        result = {
            "detailed_catalog": None,
            "more_details_website": None,
            "upcoming_new_models": None,
            "customer_sentiment": None,
            "segment_comparison": None,
            "sources": None,
        }

        for row in rows:
            sub = row["subsection"]
            content = row["content"] or ""
            if sub == _SUB_CATALOG and not result["detailed_catalog"]:
                result["detailed_catalog"] = content
            elif sub == _SUB_WEBSITE and not result["more_details_website"]:
                result["more_details_website"] = content
            elif sub == _SUB_NEW_MODELS and not result["upcoming_new_models"]:
                result["upcoming_new_models"] = content
            elif sub == _SUB_SENTIMENT and not result["customer_sentiment"]:
                result["customer_sentiment"] = content
            elif sub == _SUB_COMPARISON and not result["segment_comparison"]:
                result["segment_comparison"] = content
            elif sub == _SUB_SOURCES and not result["sources"]:
                result["sources"] = content

        # Require at least catalog + one of (new_models or segment_comparison)
        # for a valid cache hit. Website is static and sentiment is pre-existing.
        has_catalog = bool(result["detailed_catalog"])
        has_dynamic = bool(result["upcoming_new_models"]) or bool(result["segment_comparison"])

        if has_catalog and has_dynamic:
            logger.info("  Cache HIT in knowledge base for '%s'", company_name)
            return result

        logger.info("  Cache MISS in knowledge base for '%s'", company_name)
        return None
    except Exception as exc:
        logger.warning("  Knowledge base read failed: %s — proceeding without cache", exc)
        return None


def _parse_sources_text(sources_text: str) -> list[dict]:
    """
    Parse the stored sources text back into structured citation dicts.

    Stored format:  "[1] Title - URL"  (one per line)
    Returns:        [{"number": 1, "url": "...", "title": "..."}, ...]
    """
    if not sources_text:
        return []

    citations = []
    for line in sources_text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        match = re.match(r"\[(\d+)\]\s*(.+?)\s*[-–]\s*(https?://\S+)", line)
        if match:
            citations.append({
                "number": int(match.group(1)),
                "title": match.group(2).strip(),
                "url": match.group(3).strip(),
            })
    return citations


# ──────────────────────────────────────────────
# Cache Write
# ──────────────────────────────────────────────

def _escape_sql(text: str) -> str:
    """Escape a string for safe inclusion in SQL string literals."""
    return text.replace("\\", "\\\\").replace("'", "\\'")


def _merge_subsection(
    spark,
    company_id: str,
    safe_name: str,
    subsection: str,
    content_type: str,
    content: str,
    source_name: str,
) -> None:
    """Run a single MERGE for one subsection row."""
    safe_content = _escape_sql(content)
    spark.sql(f"""
        MERGE INTO {KNOWLEDGE_BASE_TABLE} AS target
        USING (
            SELECT
                '{company_id}'           AS company_id,
                '{safe_name}'            AS company_name,
                '{KB_SECTION}'           AS section,
                '{subsection}'           AS subsection,
                '{content_type}'         AS content_type,
                '{safe_content}'         AS content,
                '{KB_SOURCE_TYPE}'       AS source_type,
                '{source_name}'          AS source_name,
                '{KB_UPDATE_FREQUENCY}'  AS update_frequency,
                {KB_CONFIDENCE_SCORE}    AS confidence_score
        ) AS source
        ON UPPER(target.company_name) = UPPER(source.company_name)
           AND target.section = source.section
           AND target.subsection = source.subsection
           AND target.is_active = true
        WHEN MATCHED THEN UPDATE SET
            target.company_id = source.company_id,
            target.content_type = source.content_type,
            target.content = source.content,
            target.source_type = source.source_type,
            target.source_name = source.source_name,
            target.confidence_score = source.confidence_score,
            target.updated_at = current_timestamp()
        WHEN NOT MATCHED THEN INSERT
            (company_id, company_name, section, subsection, content_type,
             content, source_type, source_name, update_frequency,
             confidence_score, version, is_active, created_at, updated_at)
            VALUES
            (source.company_id, source.company_name, source.section,
             source.subsection, source.content_type, source.content,
             source.source_type, source.source_name, source.update_frequency,
             source.confidence_score, 1, true,
             current_timestamp(), current_timestamp())
    """)


def _cache_to_knowledge_base(
    company_id: str,
    display_name: str,
    detailed_catalog: str,
    more_details_website: str,
    upcoming_new_models: str,
    segment_comparison: str,
    sources_text: str,
) -> bool:
    """
    Write (upsert) product portfolio data to the knowledge base.

    Only writes non-empty subsections so that partial caching does not
    overwrite existing content with empty strings.

    Note: Customer Sentiment (subsection 4) is NOT written by this agent
    — it is managed by a separate pipeline.

    6-Row structure:
      Row 1: DETAILED CATALOG                              → text (JSON)
      Row 2: MORE DETAILS WEBSITE                          → text
      Row 3: NEW MODELS PLANNED WITH TENTATIVE DATE OF LAUNCH → text
      Row 4: CUSTOMER SENTIMENT ANALYSIS                   → (managed separately)
      Row 5: SEGMENT WISE COMPARATIVE ASSESSMENT WITH TMCV → text
      Row 6: SOURCES                                       → text
    """
    try:
        spark = _get_spark()
        safe_name = _escape_sql(display_name)

        # Row 1: Detailed Catalog (JSON string)
        if detailed_catalog:
            _merge_subsection(
                spark, company_id, safe_name,
                _SUB_CATALOG, "text", detailed_catalog,
                f"{KB_SOURCE_NAME}:tavily_claude",
            )

        # Row 2: More Details Website
        if more_details_website:
            _merge_subsection(
                spark, company_id, safe_name,
                _SUB_WEBSITE, "text", more_details_website,
                f"{KB_SOURCE_NAME}:static_map",
            )

        # Row 3: Upcoming New Models
        if upcoming_new_models:
            _merge_subsection(
                spark, company_id, safe_name,
                _SUB_NEW_MODELS, "text", upcoming_new_models,
                f"{KB_SOURCE_NAME}:tavily_claude",
            )

        # Row 5: Segment-wise Comparison
        if segment_comparison:
            _merge_subsection(
                spark, company_id, safe_name,
                _SUB_COMPARISON, "text", segment_comparison,
                f"{KB_SOURCE_NAME}:tavily_claude",
            )

        # Row 6: Sources
        if sources_text:
            _merge_subsection(
                spark, company_id, safe_name,
                _SUB_SOURCES, "text", sources_text,
                KB_SOURCE_NAME,
            )

        logger.info("  Cached to knowledge base: %s / %s", display_name, KB_SECTION)
        return True
    except Exception as exc:
        logger.error("  Knowledge base write failed: %s", exc)
        return False

```
