# recommendation_engine.py

**Path:** `archive\Agent Chatbot\chatbot_module\recommendation_engine.py`

## Imports
- `os`
- `json`
- `re`
- `logging`
- `requests`

## Classes

## Functions
- `_call_gemini`
- `generate_portfolio_recommendations`
- `generate_vehicle_alternatives`

## Source Code
```python

"""
Recommendation Engine
======================
Generates vehicle, segment, and portfolio-level recommendations
based on gap analysis and comparative assessment results.
"""
import os
import json
import re
import logging
import requests

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")


def _call_gemini(prompt: str) -> str:
    if not GEMINI_API_KEY:
        return ""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
        resp = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=40,
        )
        if resp.status_code == 200:
            return (
                resp.json()
                .get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
    except Exception as e:
        logger.error(f"Recommendation Gemini call failed: {e}")
    return ""


def generate_portfolio_recommendations(
    company_name: str,
    segment_comparisons: list[dict],
    catalog: list[dict],
) -> dict:
    """
    Generates actionable portfolio-level recommendations based on:
    - Segment comparison gaps/weaknesses
    - Identified missing segments
    - Overall portfolio breadth
    """
    covered_segments = {s["segment"] for s in segment_comparisons}
    all_segments = {"SCV", "LCV", "ICV", "MCV", "HCV", "BUS", "EV"}
    missing_segments = all_segments - covered_segments

    weak_segments = [
        s["segment"] for s in segment_comparisons
        if s.get("segment_competitiveness_score", 0) < 40
    ]

    prompt = (
        f"Generate strategic product portfolio recommendations for '{company_name}'.\n"
        f"Covered segments: {list(covered_segments)}\n"
        f"Missing segments: {list(missing_segments)}\n"
        f"Weak competitive segments (score < 40): {weak_segments}\n"
        f"Total products in portfolio: {len(catalog)}\n\n"
        "Return 5 actionable bullet-point recommendations to improve the portfolio "
        "against Tata Motors CV. Focus on gaps, new product launches, and pricing strategy."
    )

    recommendations_text = _call_gemini(prompt)

    return {
        "company": company_name,
        "covered_segments": list(covered_segments),
        "missing_segments": list(missing_segments),
        "weak_segments": weak_segments,
        "portfolio_breadth_score": round(len(covered_segments) / len(all_segments) * 100),
        "recommendations": recommendations_text.strip(),
    }


def generate_vehicle_alternatives(vehicle_name: str, segment: str, tata_competitors: list[str]) -> str:
    """
    Generates a narrative recommendation for switching from or to a specific vehicle.
    """
    prompt = (
        f"A fleet operator is evaluating '{vehicle_name}' in the {segment} segment. "
        f"Tata Motors alternatives are: {', '.join(tata_competitors)}.\n"
        "Write a concise 2-sentence recommendation comparing these options."
    )
    return _call_gemini(prompt)

```
