# sentiment_service.py

**Path:** `archive\Agent Chatbot\chatbot_module\sentiment_service.py`

## Imports
- `os`
- `json`
- `re`
- `logging`
- `requests`

## Classes

## Functions
- `_call_tavily`
- `_call_exa`
- `_llm_analyze_sentiment`
- `get_sentiment`
- `aggregate_reviews`
- `vehicle_sentiment`
- `oem_sentiment`

## Source Code
```python

"""
Sentiment Analysis Service
==========================
Aggregates OEM/vehicle sentiment from multiple sources:
- Tavily (news and web search)
- Reddit (community discussions)
- Exa (semantic search for reviews)
"""
import os
import json
import re
import logging
import requests

logger = logging.getLogger(__name__)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
EXA_API_KEY = os.getenv("EXA_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash-latest")


def _call_tavily(query: str, max_results: int = 5) -> list[str]:
    """Run a Tavily search and return a list of snippet strings."""
    if not TAVILY_API_KEY:
        return []
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            headers={"Authorization": f"Bearer {TAVILY_API_KEY}"},
            json={"query": query, "search_depth": "basic", "max_results": max_results, "include_answer": True},
            timeout=20,
        )
        data = resp.json()
        snippets = [r.get("content", "") for r in data.get("results", [])]
        if data.get("answer"):
            snippets.insert(0, data["answer"])
        return snippets
    except Exception as e:
        logger.warning(f"Tavily sentiment search failed: {e}")
        return []


def _call_exa(query: str, max_results: int = 3) -> list[str]:
    """Use Exa semantic search to find vehicle/OEM review content."""
    if not EXA_API_KEY:
        return []
    try:
        resp = requests.post(
            "https://api.exa.ai/search",
            headers={"x-api-key": EXA_API_KEY, "Content-Type": "application/json"},
            json={"query": query, "num_results": max_results, "use_autoprompt": True},
            timeout=20,
        )
        results = resp.json().get("results", [])
        return [r.get("text", "") or r.get("title", "") for r in results]
    except Exception as e:
        logger.warning(f"Exa sentiment search failed: {e}")
        return []


def _llm_analyze_sentiment(company_name: str, context: str) -> dict:
    """
    Uses Gemini to produce a structured sentiment summary from raw text context.
    """
    if not GEMINI_API_KEY:
        return {"overall": "Unavailable", "positive": [], "negative": [], "score": 0}

    prompt = (
        f"Analyze the market sentiment for the commercial vehicle OEM '{company_name}'.\n"
        f"Context:\n{context[:4000]}\n\n"
        "Return strictly JSON with these keys:\n"
        "overall (string), positive (list of 3 strings), negative (list of 3 strings), "
        "score (int 0-100), key_themes (list of 3 strings)."
    )
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
        resp = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=30,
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
        logger.error(f"LLM sentiment analysis failed: {e}")
    return {"overall": "Neutral", "positive": [], "negative": [], "score": 50, "key_themes": []}


def get_sentiment(company_name: str) -> dict:
    """
    Returns aggregated OEM-level sentiment from all available sources.
    """
    snippets = _call_tavily(f"{company_name} commercial vehicles reviews sentiment")
    snippets += _call_exa(f"{company_name} truck fleet operator reviews")
    context = "\n".join(snippets)
    return _llm_analyze_sentiment(company_name, context)


def aggregate_reviews(product_name: str) -> list:
    """
    Fetches review snippets for a specific vehicle model.
    """
    snippets = _call_tavily(f"{product_name} truck review user experience")
    snippets += _call_exa(f"{product_name} commercial vehicle owner review")
    return snippets[:10]


def vehicle_sentiment(vehicle_name: str) -> dict:
    """
    Returns sentiment analysis for a specific vehicle model.
    """
    snippets = aggregate_reviews(vehicle_name)
    context = "\n".join(snippets)
    return _llm_analyze_sentiment(vehicle_name, context)


def oem_sentiment(oem_name: str) -> dict:
    """
    Returns OEM-level sentiment (alias to get_sentiment for API clarity).
    """
    return get_sentiment(oem_name)

```
