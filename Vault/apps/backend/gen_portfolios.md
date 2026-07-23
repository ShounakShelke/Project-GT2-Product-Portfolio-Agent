# gen_portfolios.py

**Path:** `apps\backend\gen_portfolios.py`

## Imports
- `asyncio`
- `traceback`
- `os`
- `datetime`
- `app.services.portfolio_intelligence`

## Classes

## Functions
- `build_md`
- `_s`

## Source Code
```python
"""
Diagnostic + MD report generator for BharatBenz & Tata Motors portfolios.
Run from the backend/ folder.
"""

import asyncio
import traceback
import os
from datetime import datetime


async def generate_md_report(oem_name: str) -> dict:
    """Run portfolio generation and return structured data."""
    result = {
        "oem": oem_name,
        "error": None,
        "categories": [],
        "segments": [],
        "sentiment": None,
        "upcoming": [],
        "sources": [],
    }

    try:
        from app.services.portfolio_intelligence import PortfolioIntelligenceService

        svc = PortfolioIntelligenceService(session=None)
        report, products, sources = await svc.generate(oem_name)

        result["sources"] = sources

        if report:
            for cat in report.categories or []:
                vehicles_data = []
                for v in cat.vehicles:
                    vehicles_data.append(
                        {
                            "name": v.name,
                            "application": v.application or "—",
                            "price": v.price or "—",
                            "payload": v.payload or "—",
                            "gvw": v.gvw or "—",
                            "passengers": v.passengers or "—",
                            "range": v.range or "—",
                            "confidence": v.confidence_score,
                        }
                    )
                result["categories"].append(
                    {
                        "name": cat.category,
                        "vehicles": vehicles_data,
                    }
                )

            for sc in report.segmentComparisons or []:
                result["segments"].append(
                    {
                        "segment": sc.segment,
                        "strengths": sc.strengths,
                        "weaknesses": sc.weaknesses,
                        "matched_tata_products": sc.matched_tata_products,
                        "matched_company_products": sc.matched_company_products,
                        "market_position": sc.market_position,
                        "recommendation": sc.recommendation,
                        "score": sc.segment_competitiveness_score,
                    }
                )

            if report.upcomingModels:
                for m in report.upcomingModels:
                    result["upcoming"].append(
                        m.model_dump() if hasattr(m, "model_dump") else str(m)
                    )

            if report.marketSentiment:
                ms = report.marketSentiment
                result["sentiment"] = {
                    "overall_score": ms.overall_score,
                    "positive_themes": ms.positive_themes,
                    "negative_themes": ms.negative_themes,
                    "competitive_positioning": getattr(ms, "competitive_positioning", ""),
                    "market_opportunities": ms.market_opportunities,
                    "key_risks": ms.key_risks,
                }

    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}\n{traceback.format_exc()}"

    return result


def build_md(data: dict) -> str:
    oem = data["oem"]
    ts = datetime.now().strftime("%d %b %Y %H:%M")
    lines = []
    lines.append(f"# Portfolio Report — {oem}")
    lines.append(f"**Generated:** {ts}\n")

    if data["error"]:
        lines.append("## Generation Error\n")
        lines.append("```")
        lines.append(data["error"])
        lines.append("```\n")
        return "\n".join(lines)

    total_vehicles = sum(len(c["vehicles"]) for c in data["categories"])
    lines.append(
        f"> **{len(data['categories'])} category groups** | "
        f"**{total_vehicles} vehicles** | "
        f"**{len(data['segments'])} segment comparisons**\n"
    )
    lines.append("---\n")

    # ── Section 1: Products ────────────────────────────────────────────────────
    lines.append("## 1. Product Portfolio\n")
    if data["categories"]:
        for cat in data["categories"]:
            lines.append(f"### {cat['name']}\n")
            lines.append("| Name | Application | Price | Payload | GVW | Passengers | Range |")
            lines.append("|------|-------------|-------|---------|-----|------------|-------|")
            for v in cat["vehicles"]:

                def _s(x):
                    return str(x).replace("|", "/")

                lines.append(
                    f"| {_s(v['name'])} | {_s(v['application'])} | "
                    f"{_s(v['price'])} | {_s(v['payload'])} | {_s(v['gvw'])} | "
                    f"{_s(v['passengers'])} | {_s(v['range'])} |"
                )
            lines.append("")
    else:
        lines.append("*No products generated.*\n")

    # ── Section 2: Upcoming Models ─────────────────────────────────────────────
    lines.append("## 2. Upcoming / Future Models\n")
    if data["upcoming"]:
        for m in data["upcoming"]:
            if isinstance(m, dict):
                lines.append(
                    f"- **{m.get('name', '?')}** "
                    f"({m.get('vehicle_type', '')}/{m.get('powertrain', '')})"
                )
                lines.append(f"  - Expected: {m.get('expected_launch', 'TBD')}")
                lines.append(f"  - {m.get('description', '')}")
            else:
                lines.append(f"- {m}")
        lines.append("")
    else:
        lines.append("*No upcoming model data available.*\n")

    # ── Section 3: Comparative Analysis ───────────────────────────────────────
    lines.append("## 3. Comparative Analysis vs Tata Motors CV\n")
    if data["segments"]:
        for sc in data["segments"]:
            lines.append(f"### {sc['segment']}\n")
            if sc.get("market_position"):
                lines.append(f"**Market Position:** {sc['market_position']}\n")
            lines.append("| STRENGTHS | WEAKNESSES |")
            lines.append("|-----------|------------|")
            strs = sc.get("strengths", [])
            weaks = sc.get("weaknesses", [])
            for i in range(max(len(strs), len(weaks), 1)):
                s = f"+ {strs[i]}" if i < len(strs) else ""
                w = f"- {weaks[i]}" if i < len(weaks) else ""
                lines.append(f"| {s.replace('|', '/')} | {w.replace('|', '/')} |")
            lines.append("")
            if sc.get("matched_tata_products"):
                lines.append(
                    f"**Tata Competing Products:** {', '.join(sc['matched_tata_products'])}"
                )
            if sc.get("matched_company_products"):
                lines.append(f"**{oem} Products:** {', '.join(sc['matched_company_products'])}")
            if sc.get("recommendation"):
                lines.append(f"\n> **Recommendation:** {sc['recommendation']}")
            if sc.get("score"):
                lines.append(f"\n**Competitiveness Score: {sc['score']}/100**")
            lines.append("")
    else:
        lines.append("*No comparative analysis segments generated.*\n")

    # ── Section 4: Sentiment ───────────────────────────────────────────────────
    lines.append("## 4. Market & Sentiment Analysis\n")
    if data["sentiment"]:
        ms = data["sentiment"]
        lines.append(f"**Overall Sentiment:** {ms.get('overall_score', '—')}\n")
        if ms.get("competitive_positioning"):
            lines.append(f"**Competitive Positioning:** {ms['competitive_positioning']}\n")
        for label, key in [
            ("Positive Themes", "positive_themes"),
            ("Concerns / Negative Themes", "negative_themes"),
            ("Market Opportunities", "market_opportunities"),
            ("Key Risks", "key_risks"),
        ]:
            items = ms.get(key, [])
            if items:
                lines.append(f"**{label}:**")
                for t in items:
                    lines.append(f"- {t}")
                lines.append("")
    else:
        lines.append("*Sentiment analysis unavailable.*\n")

    # ── Section 5: Sources ─────────────────────────────────────────────────────
    lines.append("## 5. Sources\n")
    if data["sources"]:
        for src in data["sources"][:25]:
            url = getattr(src, "source_url", str(src))
            title = getattr(src, "title", url)
            lines.append(f"- [{title}]({url})")
        lines.append("")
    else:
        lines.append("*No sources recorded.*\n")

    return "\n".join(lines)


async def main():
    print("Starting portfolio generation...")
    print(f"Working dir: {os.getcwd()}\n")

    bb_data = await generate_md_report("BHARATBENZ")
    tata_data = await generate_md_report("TATA MOTORS COMMERCIAL VEHICLES")

    print(
        f"BharatBenz:  {len(bb_data['categories'])} categories, "
        f"{len(bb_data['segments'])} segments, "
        f"error={'YES' if bb_data['error'] else 'NO'}"
    )
    print(
        f"Tata Motors: {len(tata_data['categories'])} categories, "
        f"{len(tata_data['segments'])} segments, "
        f"error={'YES' if tata_data['error'] else 'NO'}"
    )

    bb_md = build_md(bb_data)
    tata_md = build_md(tata_data)

    with open("BharatBenz_Portfolio.md", "w", encoding="utf-8") as f:
        f.write(bb_md)
    with open("TataMotors_Portfolio.md", "w", encoding="utf-8") as f:
        f.write(tata_md)

    print("Saved: BharatBenz_Portfolio.md")
    print("Saved: TataMotors_Portfolio.md")

    return bb_data, tata_data, bb_md, tata_md


if __name__ == "__main__":
    asyncio.run(main())

```
