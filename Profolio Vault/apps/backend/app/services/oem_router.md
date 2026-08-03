# oem_router.py

**Path:** `apps\backend\app\services\oem_router.py`

## Imports
- `__future__`
- `logging`
- `app.schemas.research`
- `app.services.agents.dynamic_research_agent`
- `app.services.agents.tata_specialized_agent`

## Classes

## Functions
- `is_tata`

## Source Code
```python
"""
OEM Router — Adapter pattern for portfolio generation.

Routes every incoming OEM request to the correct specialist agent:

  ┌─────────────────────────────────────────────────────────────────┐
  │  OEM name                                                       │
  │     │                                                           │
  │     ▼                                                           │
  │  is_tata() ──yes──► TataSpecializedAgent                        │
  │     │                 • Loads TATA_MOTORS_CV.json               │
  │     │                 • Gap-fills only missing fields via Tavily │
  │     │                                                           │
  │     no                                                          │
  │     │                                                           │
  │     ▼                                                           │
  │  DynamicResearchAgent                                           │
  │     • Loads <OEM_SLUG>.json baseline (if it exists)            │
  │     • Full Tavily web-search expansion                          │
  │     • Crawl + extract via WebReader / PDFReader                 │
  │     • Merges baseline + crawled products                        │
  │                                                                 │
  │  Both agents return:                                            │
  │    (list[ExtractedProduct], list[DiscoveredSource], list[docs]) │
  └─────────────────────────────────────────────────────────────────┘

The downstream PortfolioIntelligenceService is completely decoupled
from which agent handled the request.
"""

from __future__ import annotations

import logging
from app.schemas.research import ExtractedProduct, DiscoveredSource

logger = logging.getLogger(__name__)

# ── Tata Motors alias registry ───────────────────────────────────────────────
TATA_ALIASES: frozenset[str] = frozenset(
    {
        "tata",
        "tata motors",
        "tata motors cv",
        "tata motors limited cv",
        "tata motors limited",
        "tata commercial vehicles",
        "tata motors commercial vehicles",
        "tml",
        "tatamotors",
    }
)


def is_tata(oem: str) -> bool:
    """Return True when the OEM name resolves to Tata Motors CV."""
    return oem.strip().lower() in TATA_ALIASES


async def route_bootstrap(
    oem: str,
    settings,
) -> tuple[list[ExtractedProduct], list[DiscoveredSource], list]:
    """
    Adapter entry-point.

    Selects the correct specialist agent for the given OEM and returns a
    unified (products, sources, documents) tuple that PortfolioIntelligenceService
    can consume without knowing which agent was used.
    """
    if is_tata(oem):
        logger.info("OEMRouter ──► TataSpecializedAgent  (oem=%r)", oem)
        from app.services.agents.tata_specialized_agent import TataSpecializedAgent

        return await TataSpecializedAgent(settings).run(oem)

    logger.info("OEMRouter ──► DynamicResearchAgent  (oem=%r)", oem)
    from app.services.agents.dynamic_research_agent import DynamicResearchAgent

    return await DynamicResearchAgent(settings).run(oem)

```
