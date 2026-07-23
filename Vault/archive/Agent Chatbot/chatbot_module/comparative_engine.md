# comparative_engine.py

**Path:** `archive\Agent Chatbot\chatbot_module\comparative_engine.py`

## Imports
- `os`
- `json`
- `re`
- `logging`
- `requests`

## Classes

## Functions
- `_load_tata_benchmark`
- `_categorize_tata_product`
- `_call_gemini`
- `generate_segment_comparison`

## Source Code
```python

"""
Comparative Analysis Engine
============================
Implements Segment-wise Comparative Assessment vs Tata Motors CV.
Uses the TATA_MOTORS_CV.json golden benchmark as the reference dataset.
"""
import os
import json
import re
import logging
import requests

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")

TATA_BENCHMARK_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "backend", "data", "sources", "companies", "TATA_MOTORS_CV.json"
)

SEGMENT_ORDER = ["SCV", "LCV", "ICV", "MCV", "HCV", "BUS", "EV"]

# Simple heuristic category mapping for Tata benchmark data
TATA_CATEGORY_KEYWORDS = {
    "SCV": ["ace", "super ace", "yodha mini"],
    "LCV": ["407", "tata 407", "ultra", "xenon"],
    "ICV": ["1109", "1512", "lpt"],
    "MCV": ["1618", "1918"],
    "HCV": ["prima", "signa", "2518"],
    "BUS": ["starbus", "bus", "winger"],
    "EV":  ["ev", "electric"],
}


def _load_tata_benchmark() -> list[dict]:
    try:
        with open(TATA_BENCHMARK_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Could not load Tata benchmark: {e}")
        return []


def _categorize_tata_product(product: dict) -> str:
    name = product.get("name", "").lower()
    for seg, keywords in TATA_CATEGORY_KEYWORDS.items():
        if any(kw in name for kw in keywords):
            return seg
    return "OTHER"


def _call_gemini(prompt: str) -> dict | None:
    if not GEMINI_API_KEY:
        return None
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
        resp = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=40,
        )
        if resp.status_code == 200:
            text = (
                resp.json()
                .get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                return json.loads(match.group(0))
    except Exception as e:
        logger.error(f"Gemini call failed: {e}")
    return None


def generate_segment_comparison(company_name: str, company_products: list[dict]) -> list[dict]:
    """
    Generates a segment-wise comparative assessment for the given OEM vs Tata Motors CV.
    Returns a list of segment comparison dicts.
    """
    tata_products = _load_tata_benchmark()
    comparisons = []

    for segment in SEGMENT_ORDER:
        # Filter target OEM products for this segment
        target_segment = [p for p in company_products if p.get("segment", "").upper() == segment]
        # Filter Tata products for this segment
        tata_segment = [p for p in tata_products if _categorize_tata_product(p) == segment]

        if not target_segment and not tata_segment:
            continue

        target_summary = [{"name": p.get("name"), "payload": p.get("payload"), "gvw": p.get("GVW")} for p in target_segment[:4]]
        tata_summary = [{"name": p.get("name"), "payload": p.get("payload"), "gvw": p.get("gvw")} for p in tata_segment[:4]]

        prompt = (
            f"Generate a business-focused segment comparison for '{company_name}' vs 'Tata Motors' in the {segment} segment.\n"
            f"{company_name} products: {json.dumps(target_summary)}\n"
            f"Tata Motors products: {json.dumps(tata_summary)}\n"
            "Return strictly JSON:\n"
            "{ \"strengths\": [\"...\", \"...\"], \"weaknesses\": [\"...\", \"...\"], "
            "\"market_position\": \"...\", \"recommendation\": \"...\", \"score\": 0-100 }"
        )

        result = _call_gemini(prompt)
        if result:
            comparisons.append({
                "segment": segment,
                "matched_company_products": [p.get("name") for p in target_segment[:4]],
                "matched_tata_products": [p.get("name") for p in tata_segment[:4]],
                "strengths": result.get("strengths", []),
                "weaknesses": result.get("weaknesses", []),
                "market_position": result.get("market_position", ""),
                "recommendation": result.get("recommendation", ""),
                "segment_competitiveness_score": result.get("score", 0),
            })
        else:
            comparisons.append({
                "segment": segment,
                "matched_company_products": [p.get("name") for p in target_segment[:4]],
                "matched_tata_products": [p.get("name") for p in tata_segment[:4]],
                "strengths": [],
                "weaknesses": ["Data unavailable for LLM comparison."],
                "market_position": "Unknown",
                "recommendation": "",
                "segment_competitiveness_score": 0,
            })

    return comparisons

```
