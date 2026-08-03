# diag_bharatbenz.py

**Path:** `archive\diag_bharatbenz.py`

## Imports
- `asyncio`
- `sys`
- `traceback`
- `os`
- `app.core.config`
- `app.services.oem_router`
- `app.services.agents.dynamic_research_agent`
- `app.services.portfolio_intelligence`

## Classes

## Functions

## Source Code
```python
"""
Diagnostic script: runs BharatBenz portfolio generation and captures full traceback.
"""
import asyncio
import sys
import traceback
import os

os.chdir(os.path.join(os.path.dirname(__file__), "backend"))
sys.path.insert(0, "backend")

async def diagnose_bharatbenz():
    print("=" * 60)
    print("BHARATBENZ PORTFOLIO DIAGNOSTICS")
    print("=" * 60)

    from app.core.config import get_settings
    settings = get_settings()
    print(f"\nSettings:")
    print(f"  enable_live_fetch: {settings.enable_live_fetch}")
    print(f"  tavily_api_key: {'SET' if settings.tavily_api_key else 'MISSING'}")
    print(f"  gemini_api_key: {'SET' if settings.gemini_api_key else 'MISSING'}")
    print(f"  groq_api_key:   {'SET' if settings.groq_api_key else 'MISSING'}")
    print(f"  storage_root:   {settings.storage_root}")

    print("\n--- Step 1: Test OEM Router ---")
    try:
        from app.services.oem_router import is_tata, route_bootstrap
        print(f"  is_tata('BHARATBENZ'): {is_tata('BHARATBENZ')}")
        print(f"  is_tata('bharatbenz'): {is_tata('bharatbenz')}")
    except Exception as e:
        print(f"  ERROR: {e}")
        traceback.print_exc()

    print("\n--- Step 2: Test DynamicResearchAgent bootstrap ---")
    try:
        from app.services.agents.dynamic_research_agent import DynamicResearchAgent
        agent = DynamicResearchAgent(settings)
        products, sources, docs = await agent.run("BHARATBENZ")
        print(f"  Products: {len(products)}")
        print(f"  Sources:  {len(sources)}")
        for p in products[:5]:
            print(f"    - {p.product_name} | {p.category}")
    except Exception as e:
        print(f"  ERROR in DynamicResearchAgent: {e}")
        traceback.print_exc()

    print("\n--- Step 3: Test PortfolioIntelligenceService.generate ---")
    try:
        from app.services.portfolio_intelligence import PortfolioIntelligenceService
        svc = PortfolioIntelligenceService(session=None)
        report, products, sources = await svc.generate("BHARATBENZ")
        cats = report.categories if report else []
        vehicles = [v for cat in cats for v in cat.vehicles]
        print(f"  Report OEM: {report.oem if report else 'None'}")
        print(f"  Categories: {len(cats)}")
        print(f"  Vehicles:   {len(vehicles)}")
        print(f"  Segment comparisons: {len(report.segmentComparisons) if report and report.segmentComparisons else 0}")
        for v in vehicles[:5]:
            print(f"    - {v.name}")
    except Exception as e:
        print(f"  ERROR in PortfolioIntelligenceService: {e}")
        traceback.print_exc()

asyncio.run(diagnose_bharatbenz())

```
