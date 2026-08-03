# config.py

**Path:** `archive\Agent Chatbot\chatbot_module\config.py`

## Imports
- `importlib.util`
- `os`
- `re`
- `logging`
- `threading`
- `time`
- `typing`
- `dataclasses`
- `subprocess`
- `sys`
- `pyspark.sql`

## Classes
- `ProductPortfolioResult`
- `TavilyRateLimiter`

## Functions
- `is_pv_company`
- `_resolve_company`
- `_get_spark`
- `source_quality_score`
- `__init__`
- `wait`

## Source Code
```python
"""
Product Portfolio Agent — Configuration & Constants
==============================================================
Central configuration for the Product Portfolio Agent pipeline.
Contains all constants, company aliases, API keys, data classes,
and shared helpers.

Imported by all sub-modules:
    from config import COMPANY_ALIASES, logger, ProductPortfolioResult, ...
"""

# ──────────────────────────────────────────────
# Self-install dependencies (only if missing)
# ──────────────────────────────────────────────
import importlib.util

_REQUIRED_PACKAGES = {
    "tavily":   "tavily-python",
    "openai":   "openai",
    "requests": "requests",
}

_missing = [pip_name for mod, pip_name in _REQUIRED_PACKAGES.items()
            if importlib.util.find_spec(mod) is None]

if _missing:
    import subprocess
    import sys
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--quiet"] + _missing,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

# ──────────────────────────────────────────────
# Imports
# ──────────────────────────────────────────────
import os
import re
import logging
import threading
import time
from typing import Optional
from dataclasses import dataclass, field


# ──────────────────────────────────────────────
# Knowledge Base Delta Table
# ──────────────────────────────────────────────
KNOWLEDGE_BASE_TABLE = "cv_d_service.fmaai.cir_knowledge_base"
KB_SECTION = "PRODUCT PORTFOLIO"
KB_SOURCE_TYPE = "llm"
KB_SOURCE_NAME = "product_portfolio_agent"
KB_UPDATE_FREQUENCY = "monthly"
KB_CONFIDENCE_SCORE = 0.85


# ──────────────────────────────────────────────
# Company Alias Map
# ──────────────────────────────────────────────
# Maps user-friendly / shorthand names to canonical company_id and display_name
# as registered in cir_knowledge_base.
#
# Key   = lowercased alias
# Value = (canonical_company_id, canonical_display_name)
# ──────────────────────────────────────────────
COMPANY_ALIASES: dict[str, tuple[str, str]] = {
    # Tata Motors variants
    "tata motors cv":                       ("tata_motors_commercial_vehicles", "TATA MOTORS LIMITED"),
    "tata motors commercial vehicles":      ("tata_motors_commercial_vehicles", "TATA MOTORS LIMITED"),
    "tata motors":                          ("tata_motors_commercial_vehicles", "TATA MOTORS LIMITED"),
    "tata motors limited":                  ("tata_motors_commercial_vehicles", "TATA MOTORS LIMITED"),
    "tmcv":                                 ("tata_motors_commercial_vehicles", "TATA MOTORS LIMITED"),
    # Daimler / BharatBenz variants
    "daimler india cv":                     ("daimler_commercial_vehicles", "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"),
    "daimler india commercial vehicles":    ("daimler_commercial_vehicles", "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"),
    "daimler india":                        ("daimler_commercial_vehicles", "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"),
    "bharatbenz":                           ("daimler_commercial_vehicles", "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD"),
    # Volvo Eicher variants
    "volvo eicher cv":                      ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    "volvo eicher commercial vehicles":     ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    "volvo eicher":                         ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    "ve commercial vehicles":               ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    "vecv":                                 ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    "eicher trucks and buses":              ("volvo_eicher_commercial_vehicles", "VE COMMERCIAL VEHICLES LIMITED"),
    # Ashok Leyland
    "ashok leyland":                        ("ashok_leyland", "ASHOK LEYLAND LIMITED"),
    "ashok leyland limited":                ("ashok_leyland", "ASHOK LEYLAND LIMITED"),
    # Euler Motors
    "euler motors":                         ("euler_motors", "EULER MOTORS PVT LTD"),
    "euler motors pvt ltd":                 ("euler_motors", "EULER MOTORS PVT LTD"),
    # Force Motors
    "force motors":                         ("force_motors", "FORCE MOTORS LIMITED"),
    "force motors limited":                 ("force_motors", "FORCE MOTORS LIMITED"),
    # JBM Auto
    "jbm auto":                             ("jbm_auto", "JBM AUTO LIMITED"),
    "jbm auto limited":                     ("jbm_auto", "JBM AUTO LIMITED"),
    "jbm buses":                            ("jbm_auto", "JBM AUTO LIMITED"),
    # Montra Electric
    "montra electric":                      ("montra_electric", "MONTRA ELECTRIC"),
    # Olectra Greentech
    "olectra greentech":                    ("olectra_greentech", "OLECTRA GREENTECH LIMITED"),
    "olectra greentech limited":            ("olectra_greentech", "OLECTRA GREENTECH LIMITED"),
    "olectra":                              ("olectra_greentech", "OLECTRA GREENTECH LIMITED"),
    # SML Isuzu
    "sml isuzu":                            ("sml_isuzu", "SML ISUZU LIMITED"),
    "sml isuzu limited":                    ("sml_isuzu", "SML ISUZU LIMITED"),
    # Switch Mobility
    "switch mobility":                      ("switch_mobility", "SWITCH MOBILITY LIMITED"),
    "switch mobility limited":              ("switch_mobility", "SWITCH MOBILITY LIMITED"),
    # Piaggio
    "piaggio":                              ("piaggio_vehicles", "PIAGGIO VEHICLES INDIA"),
    "piaggio vehicles india":               ("piaggio_vehicles", "PIAGGIO VEHICLES INDIA"),
    # Altigreen
    "altigreen":                            ("altigreen", "ALTIGREEN"),
    # Atul Auto
    "atul auto":                            ("atul_auto", "ATUL AUTO"),
    # Blue Energy Motors
    "blue energy motors":                   ("blue_energy_motors", "BLUE ENERGY MOTORS"),
    # EKA Mobility
    "eka mobility":                         ("eka_mobility", "EKA MOBILITY"),
    # Omega Seiki Mobility
    "omega seiki mobility":                 ("omega_seiki_mobility", "OMEGA SEIKI MOBILITY"),
    "omega seiki":                          ("omega_seiki_mobility", "OMEGA SEIKI MOBILITY"),
    # Kinetic Green
    "kinetic green":                        ("kinetic_green", "KINETIC GREEN"),
    # Strom Motors
    "strom motors":                         ("strom_motors", "STROM MOTORS"),
    # Mahindra (all variations → single canonical name)
    "mahindra commercial vehicles":         ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    "mahindra truck and bus":               ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    "mahindra":                             ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    "mahindra & mahindra":                  ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    "mahindra & mahindra limited":          ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    "mahindra and mahindra limited":        ("mahindra_mahindra", "MAHINDRA & MAHINDRA"),
    # Isuzu
    "isuzu india":                          ("isuzu_india", "ISUZU INDIA"),
    "isuzu":                                ("isuzu_india", "ISUZU INDIA"),
    # Scania
    "scania india":                         ("scania_india", "SCANIA INDIA"),
    "scania":                               ("scania_india", "SCANIA INDIA"),
    # Volvo Buses
    "volvo buses india":                    ("volvo_buses_india", "VOLVO BUSES INDIA"),
    "volvo buses":                          ("volvo_buses_india", "VOLVO BUSES INDIA"),
}


# ──────────────────────────────────────────────
# PV (Passenger Vehicle) Company Exclusion List
# ──────────────────────────────────────────────
PV_EXCLUDED_COMPANIES: set[str] = {
    "hyundai india",
    "kia india",
    "toyota kirloskar",
}


def is_pv_company(company_name: str) -> bool:
    """Return True if the company is a PV manufacturer and should be excluded."""
    return company_name.strip().lower() in PV_EXCLUDED_COMPANIES


# ──────────────────────────────────────────────
# Tavily API Keys & Settings
# ──────────────────────────────────────────────
TAVILY_API_KEYS: list[tuple[str, str]] = [
    ("Parth 1",    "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"),
    ("ParthD 2",   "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"),
    ("ParthM 3",   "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"),
    ("Piyush",     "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"),
    ("Rajashri",   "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"),
    ("Rohith",     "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"),
    ("Riyana",     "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"),
    ("Ojas",       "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"),
    ("Ojas 2",     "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"),
]

TAVILY_EXCLUDE_DOMAINS = ["wikipedia.org"]
TAVILY_SEARCH_DEPTH = "advanced"
TAVILY_MAX_RESULTS = 5


# ──────────────────────────────────────────────
# Search Domain Configuration (Product Portfolio-specific)
# ──────────────────────────────────────────────

# Automotive / product review domains
PRODUCT_DOMAINS = [
    "91trucks.com", "trucksbuses.com", "autocarindia.com",
    "autocarpro.in", "motorindiaonline.in", "overdrive.in",
    "team-bhp.com", "cardekho.com", "bikedekho.com",
    "91wheels.com", "motorbeam.com", "rushlane.com",
    "manufacturingtodayindia.com", "financialexpress.com",
    "economictimes.indiatimes.com", "livemint.com",
    "business-standard.com", "ndtvprofit.com",
]

# Source quality tiers (for ranking search results)
TIER_1_DOMAINS = {
    "91trucks.com", "trucksbuses.com", "autocarindia.com",
    "autocarpro.in", "overdrive.in",
}
TIER_2_DOMAINS = {
    "economictimes.indiatimes.com", "livemint.com", "business-standard.com",
    "ndtvprofit.com", "cnbctv18.com", "financialexpress.com",
    "motorindiaonline.in", "manufacturingtodayindia.com",
}
TIER_3_DOMAINS = {
    "team-bhp.com", "motorbeam.com", "rushlane.com",
    "91wheels.com", "cardekho.com",
}


# ──────────────────────────────────────────────
# LLM Configuration
# ──────────────────────────────────────────────
LLM_MODEL = "databricks-claude-sonnet-4"
LLM_MAX_TOKENS = 4096
LLM_TEMPERATURE = 0.3


# ──────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────
logger = logging.getLogger("product_portfolio_agent")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s [%(name)s] %(levelname)s: %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


# ──────────────────────────────────────────────
# Data Classes
# ──────────────────────────────────────────────

@dataclass
class ProductPortfolioResult:
    """
    Result of a product portfolio analysis generation.

    The orchestrator receives 6 distinct subsections:
        detailed_catalog:       Subsection 1 — Product catalog JSON (segment-wise table)
        more_details_website:   Subsection 2 — Company website link
        upcoming_new_models:    Subsection 3 — New models text
        customer_sentiment:     Subsection 4 — Customer sentiment (pre-existing, skip)
        segment_comparison:     Subsection 5 — Segment-wise comparison with TMCV
        sources_text:           Subsection 6 — Consolidated sources

    Additional fields:
        company:                Input company name
        success:                Whether generation succeeded
        company_id:             Canonical company ID
        source:                 "knowledge_base" or "tavily_claude"
        tavily_credits_used:    Number of Tavily API credits consumed
        tavily_key_used:        Which API key was used
        cached_to_kb:           Whether result was written to knowledge base
        raw_search_results:     Raw search result dicts from Tavily/DDG
        error:                  Error message if generation failed
    """
    company: str
    success: bool = False
    company_id: str = ""
    source: str = ""
    # Subsection 1: Detailed catalog JSON
    detailed_catalog: Optional[str] = None
    # Subsection 2: Website link
    more_details_website: Optional[str] = None
    # Subsection 3: Upcoming new models
    upcoming_new_models: Optional[str] = None
    # Subsection 4: Customer sentiment (pre-existing, not generated here)
    customer_sentiment: Optional[str] = None
    # Subsection 5: Segment-wise comparison with TMCV
    segment_comparison: Optional[str] = None
    # Subsection 6: Consolidated sources
    sources_text: str = ""
    citations: list[dict] = field(default_factory=list)
    tavily_credits_used: int = 0
    tavily_key_used: str = ""
    cached_to_kb: bool = False
    raw_search_results: list[dict] = field(default_factory=list)
    error: Optional[str] = None


# ──────────────────────────────────────────────
# Shared Helpers
# ──────────────────────────────────────────────

def _resolve_company(company_name: str) -> tuple[str, str]:
    """
    Resolve a company name to its canonical (company_id, display_name).
    Checks COMPANY_ALIASES first, then auto-generates for unknown companies.
    """
    key = company_name.strip().lower()

    if key in COMPANY_ALIASES:
        company_id, display_name = COMPANY_ALIASES[key]
        logger.info("  Alias resolved: '%s' → %s (%s)", company_name, company_id, display_name)
        return company_id, display_name

    # Auto-generate for unknown companies
    cleaned = re.sub(r"[^\w\s]", "", company_name)
    company_id = re.sub(r"\s+", "_", cleaned.strip()).lower()
    display_name = company_name.upper()
    logger.info("  Auto-generated id: '%s' → %s (%s)", company_name, company_id, display_name)
    return company_id, display_name


def _get_spark():
    """Get the active SparkSession (available in Databricks runtime)."""
    try:
        from pyspark.sql import SparkSession
        spark = SparkSession.builder.getOrCreate()
        if spark is None:
            raise RuntimeError("No active SparkSession")
        return spark
    except Exception:
        raise RuntimeError(
            "SparkSession not available. This function requires Databricks runtime."
        )


# ──────────────────────────────────────────────
# Search Helpers
# ──────────────────────────────────────────────

def source_quality_score(result: dict) -> int:
    """Rank search results by source quality (lower = better)."""
    url = result.get("url", "").lower()
    engine_score = 0 if result.get("source") == "Tavily" else 10
    domain_score = 30
    for d in TIER_1_DOMAINS:
        if d in url:
            domain_score = 0
            break
    else:
        for d in TIER_2_DOMAINS:
            if d in url:
                domain_score = 10
                break
        else:
            for d in TIER_3_DOMAINS:
                if d in url:
                    domain_score = 20
                    break
    return engine_score + domain_score


class TavilyRateLimiter:
    """Thread-safe rate limiter for Tavily API (100 req/min)."""
    def __init__(self, max_per_minute: int = 90):
        self.min_interval = 60.0 / max_per_minute
        self.last_call = 0.0
        self.call_count = 0
        self._lock = threading.Lock()

    def wait(self):
        with self._lock:
            now = time.time()
            elapsed = now - self.last_call
            if elapsed < self.min_interval:
                time.sleep(self.min_interval - elapsed)
            self.last_call = time.time()
            self.call_count += 1


# Global rate limiter instance
tavily_limiter = TavilyRateLimiter(max_per_minute=90)

```
