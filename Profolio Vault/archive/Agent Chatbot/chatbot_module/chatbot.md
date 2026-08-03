# chatbot.py

**Path:** `archive\Agent Chatbot\chatbot_module\chatbot.py`

## Imports
- `os`
- `sys`
- `json`
- `re`
- `time`
- `traceback`
- `pathlib`
- `typing`
- `datetime`
- `google`
- `google.genai`
- `tavily`
- `groq`
- `importlib.util`
- `subprocess`

## Classes
- `LocalDB`
- `WebSearcher`
- `LLMClient`
- `IntentDetector`
- `CVChatbot`

## Functions
- `_ensure`
- `_err`
- `_is_rate_limit`
- `_retry_delay`
- `run`
- `__init__`
- `_load`
- `resolve_oem`
- `get_all_oems`
- `get_products_by_oem`
- `get_products_by_category`
- `get_ev_products`
- `search_product`
- `get_metadata`
- `build_context_for_oem`
- `build_comparison_context`
- `search`
- `format_results`
- `__init__`
- `_gemini_call`
- `_groq_call`
- `chat`
- `reset_history`
- `detect`
- `_extract_oems`
- `__init__`
- `answer`
- `_build_db_context`
- `_build_web_query`
- `reset`

## Source Code
```python
"""
OEM Product Portfolio Chatbot
===========================================
Intelligent terminal chatbot for querying commercial vehicle OEM data.
Uses a 3-layer pipeline:
  1. Local JSON DB  — structured product/OEM data (database/json/Company_Product_Details_KG.json)
  2. Gemini LLM (primary) + Groq LLaMA (fallback) — reasoning, Q&A, comparison
  3. Tavily Search  — live web enrichment when local data is insufficient

LLM strategy:
  - Primary:  Gemini 2.0 Flash (via google-generativeai)
  - Fallback: Groq llama-3.3-70b-versatile  (auto-switch on 429 / quota errors)
  - Both providers implement automatic retry with exponential backoff

Error handling:
  - All errors are caught and printed as JSON to the terminal.
"""

import os
import sys
import json
import re
import time
import traceback
from pathlib import Path
from typing import Optional
from datetime import datetime

# ── Path setup ────────────────────────────────────────────────────
_DIR = Path(__file__).resolve().parent
_DB_PATH = _DIR / "database" / "json" / "Company_Product_Details_KG.json"
_WEBSITES_PATH = _DIR / "database" / "json" / "company_websites.json"

# Load .env manually (no python-dotenv required)
_ENV_PATH = _DIR / ".env"
if _ENV_PATH.exists():
    for _line in _ENV_PATH.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            os.environ.setdefault(_k.strip(), _v.strip())

# ── Force UTF-8 output (fixes ₹ and other Unicode on Windows) ────
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ── Install missing packages silently ─────────────────────────────
def _ensure(module: str, pip_name: str):
    import importlib.util
    if importlib.util.find_spec(module) is None:
        import subprocess
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", pip_name],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

_ensure("google.genai", "google-genai")
_ensure("tavily", "tavily-python")
_ensure("requests", "requests")
_ensure("groq", "groq")

from google import genai
from google.genai import types as genai_types
from tavily import TavilyClient
import groq as groq_sdk


# ══════════════════════════════════════════════════════════════════
# Error Reporter — always prints JSON to terminal
# ══════════════════════════════════════════════════════════════════

def _err(stage: str, exc: Exception, extra: dict = None) -> None:
    """Print a structured JSON error block to terminal."""
    payload = {
        "error": True,
        "stage": stage,
        "type": type(exc).__name__,
        "message": str(exc),
        "traceback": traceback.format_exc().strip().splitlines()[-5:],
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    if extra:
        payload.update(extra)
    print("\n[ERROR JSON]", flush=True)
    print(json.dumps(payload, indent=2, ensure_ascii=False), flush=True)


# ══════════════════════════════════════════════════════════════════
# OEM Registry — canonical 34 companies
# ══════════════════════════════════════════════════════════════════

KNOWN_OEMS = [
    "ALTIGREEN", "ARRIVAL", "ASHOK LEYLAND LIMITED", "ASHWA MOBILITY",
    "ATUL AUTO", "BLUE ENERGY MOTORS", "DAF TRUCKS",
    "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD", "EINRIDE", "EKA MOBILITY",
    "EULER MOTORS PVT LTD", "FORCE MOTORS LIMITED", "GREENPOWER MOTOR",
    "ISUZU INDIA", "JBM AUTO LIMITED", "KINETIC GREEN", "LION ELECTRIC",
    "MONTRA ELECTRIC", "NIKOLA", "OLECTRA GREENTECH LIMITED",
    "OMEGA SEIKI MOBILITY", "PIAGGIO VEHICLES INDIA", "PROTERRA",
    "SCANIA INDIA", "SML ISUZU LIMITED", "STROM MOTORS",
    "SWITCH MOBILITY LIMITED", "TATA MOTORS LIMITED CV", "VAYVE MOBILITY",
    "VE COMMERCIAL VEHICLES LIMITED", "VOLTA TRUCKS", "VOLVO BUSES INDIA",
    "WARDWIZARD INNOVATIONS", "XOS TRUCKS",
]

# Common aliases → canonical OEM name (lowercase key)
OEM_ALIASES: dict[str, str] = {
    "altigreen": "ALTIGREEN",
    "arrival": "ARRIVAL",
    "ashok leyland": "ASHOK LEYLAND LIMITED",
    "ashok leyland limited": "ASHOK LEYLAND LIMITED",
    "al": "ASHOK LEYLAND LIMITED",
    "ashwa": "ASHWA MOBILITY",
    "ashwa mobility": "ASHWA MOBILITY",
    "atul auto": "ATUL AUTO",
    "atul": "ATUL AUTO",
    "blue energy": "BLUE ENERGY MOTORS",
    "blue energy motors": "BLUE ENERGY MOTORS",
    "daf": "DAF TRUCKS",
    "daf trucks": "DAF TRUCKS",
    "daimler": "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD",
    "daimler india": "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD",
    "bharatbenz": "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD",
    "dicv": "DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD",
    "einride": "EINRIDE",
    "eka": "EKA MOBILITY",
    "eka mobility": "EKA MOBILITY",
    "euler": "EULER MOTORS PVT LTD",
    "euler motors": "EULER MOTORS PVT LTD",
    "force motors": "FORCE MOTORS LIMITED",
    "force": "FORCE MOTORS LIMITED",
    "greenpower": "GREENPOWER MOTOR",
    "greenpower motor": "GREENPOWER MOTOR",
    "isuzu": "ISUZU INDIA",
    "isuzu india": "ISUZU INDIA",
    "jbm": "JBM AUTO LIMITED",
    "jbm auto": "JBM AUTO LIMITED",
    "kinetic green": "KINETIC GREEN",
    "kinetic": "KINETIC GREEN",
    "lion electric": "LION ELECTRIC",
    "lion": "LION ELECTRIC",
    "montra": "MONTRA ELECTRIC",
    "montra electric": "MONTRA ELECTRIC",
    "nikola": "NIKOLA",
    "olectra": "OLECTRA GREENTECH LIMITED",
    "olectra greentech": "OLECTRA GREENTECH LIMITED",
    "omega seiki": "OMEGA SEIKI MOBILITY",
    "omega": "OMEGA SEIKI MOBILITY",
    "piaggio": "PIAGGIO VEHICLES INDIA",
    "proterra": "PROTERRA",
    "scania": "SCANIA INDIA",
    "scania india": "SCANIA INDIA",
    "sml isuzu": "SML ISUZU LIMITED",
    "sml": "SML ISUZU LIMITED",
    "strom": "STROM MOTORS",
    "strom motors": "STROM MOTORS",
    "switch": "SWITCH MOBILITY LIMITED",
    "switch mobility": "SWITCH MOBILITY LIMITED",
    "tata": "TATA MOTORS LIMITED CV",
    "tata motors": "TATA MOTORS LIMITED CV",
    "tmcv": "TATA MOTORS LIMITED CV",
    "tata motors cv": "TATA MOTORS LIMITED CV",
    "vayve": "VAYVE MOBILITY",
    "vayve mobility": "VAYVE MOBILITY",
    "vecv": "VE COMMERCIAL VEHICLES LIMITED",
    "ve commercial": "VE COMMERCIAL VEHICLES LIMITED",
    "volvo eicher": "VE COMMERCIAL VEHICLES LIMITED",
    "eicher": "VE COMMERCIAL VEHICLES LIMITED",
    "volta": "VOLTA TRUCKS",
    "volta trucks": "VOLTA TRUCKS",
    "volvo buses": "VOLVO BUSES INDIA",
    "volvo": "VOLVO BUSES INDIA",
    "wardwizard": "WARDWIZARD INNOVATIONS",
    "xos": "XOS TRUCKS",
    "xos trucks": "XOS TRUCKS",
}


# ══════════════════════════════════════════════════════════════════
# Database Layer — load & query local JSON
# ══════════════════════════════════════════════════════════════════

class LocalDB:
    """Loads and indexes the Company_Product_Details_KG.json for fast queries."""

    def __init__(self):
        self._data: dict = {}
        self._oem_map: dict[str, dict] = {}   # canonical_name → oem_dict
        self._loaded = False
        self._load()

    def _load(self):
        try:
            raw = _DB_PATH.read_text(encoding="utf-8")
            self._data = json.loads(raw)
            for oem in self._data.get("oems", []):
                name = oem.get("name", "").upper()
                self._oem_map[name] = oem
                # Also index by oem_id
                self._oem_map[oem.get("oem_id", "").upper()] = oem
            self._loaded = True
        except Exception as e:
            _err("LocalDB._load", e, {"db_path": str(_DB_PATH)})

    # ── OEM lookup ─────────────────────────────────────────────────
    def resolve_oem(self, name: str) -> Optional[dict]:
        """Find OEM dict by name or alias. Returns None if not found."""
        key = name.strip().lower()
        canonical = OEM_ALIASES.get(key)
        if not canonical:
            # fuzzy: check if key is substring of any known OEM
            for oem_name in KNOWN_OEMS:
                if key in oem_name.lower() or oem_name.lower() in key:
                    canonical = oem_name
                    break
        if canonical:
            oem = self._oem_map.get(canonical.upper())
            if oem:
                return oem
            # Partial match in map keys
            for k, v in self._oem_map.items():
                if canonical.upper() in k:
                    return v
        return None

    def get_all_oems(self) -> list[dict]:
        """Return all OEM dicts."""
        return self._data.get("oems", [])

    # ── Product queries ────────────────────────────────────────────
    def get_products_by_oem(self, oem_name: str) -> list[dict]:
        oem = self.resolve_oem(oem_name)
        if not oem:
            return []
        return oem.get("products", [])

    def get_products_by_category(self, oem_name: str, category_hint: str) -> list[dict]:
        """Filter products by category/segment keyword (EV, HCV, SCV, Bus, etc.)."""
        products = self.get_products_by_oem(oem_name)
        hint = category_hint.lower()
        return [
            p for p in products
            if hint in (p.get("category") or "").lower()
            or hint in (p.get("sub_category") or "").lower()
            or any(hint in str(a).lower() for a in p.get("application", []))
        ]

    def get_ev_products(self, oem_name: str) -> list[dict]:
        """Return all EV products of an OEM."""
        products = self.get_products_by_oem(oem_name)
        return [
            p for p in products
            if "ev" in (p.get("category") or "").lower()
            or "electric" in (p.get("category") or "").lower()
            or "ev" in (p.get("model_name") or "").lower()
        ]

    def search_product(self, model_query: str) -> list[tuple[str, dict]]:
        """Search for a product model across all OEMs. Returns (oem_name, product) pairs."""
        q = model_query.lower()
        results = []
        for oem in self.get_all_oems():
            for p in oem.get("products", []):
                mn = (p.get("model_name") or "").lower()
                if q in mn or mn in q:
                    results.append((oem.get("name", ""), p))
        return results

    def get_metadata(self) -> dict:
        return self._data.get("metadata", {})

    def build_context_for_oem(self, oem_name: str, max_products: int = 20) -> str:
        """Build a text summary of OEM data for LLM context."""
        oem = self.resolve_oem(oem_name)
        if not oem:
            return f"No local data found for OEM: {oem_name}"

        lines = [
            f"OEM: {oem.get('name', 'N/A')}",
            f"Country: {oem.get('country') or 'N/A'}",
            f"Headquarters: {oem.get('headquarters') or 'N/A'}",
            f"Founded: {oem.get('founded') or 'N/A'}",
            f"Website: {oem.get('website') or 'N/A'}",
            f"Ownership: {oem.get('ownership') or 'N/A'}",
            f"Parent Company: {oem.get('parent_company') or 'N/A'}",
            f"Stock Symbol: {oem.get('stock_symbol') or 'N/A'}",
            f"Annual Revenue: {oem.get('annual_revenue') or 'N/A'}",
            f"Employees: {oem.get('employees') or 'N/A'}",
            f"Description: {oem.get('description') or 'N/A'}",
            f"Manufacturing Locations: {', '.join(oem.get('manufacturing_locations') or []) or 'N/A'}",
            "",
            f"Products ({len(oem.get('products', []))} total):",
        ]

        for p in oem.get("products", [])[:max_products]:
            spec = p.get("technical_specifications", {})
            weight = spec.get("weight", {})
            ev = spec.get("ev_specifications", {})
            engine = spec.get("engine", {})
            dims = spec.get("dimensions", {})
            perf = spec.get("performance", {})
            comm = p.get("commercial_information", {})
            cabin = spec.get("cabin_information", {})
            pax = spec.get("passenger_information", {})
            maint = p.get("maintenance", {})
            dealer = p.get("dealer_information", {})
            market = p.get("market_intelligence", {})
            reg = p.get("regulatory", {})
            fin = p.get("financial_information", {})

            prod_lines = [
                f"  - Model: {p.get('model_name') or 'N/A'}",
                f"    Category: {p.get('category') or 'N/A'}",
                f"    Status: {p.get('status') or 'Active'}",
                f"    Launch Date: {p.get('launch_date') or 'N/A'}",
                f"    Applications: {', '.join(p.get('application', [])) or 'N/A'}",
            ]
            # Commercial
            if any(v for v in comm.values() if v):
                prod_lines.append(f"    Price: {comm.get('price') or comm.get('ex_showroom_price') or 'N/A'}")
                prod_lines.append(f"    Warranty: {comm.get('warranty') or 'N/A'}")
            # Weight
            if any(v for v in weight.values() if v):
                prod_lines.append(f"    Payload: {weight.get('payload') or 'N/A'}")
                prod_lines.append(f"    GVW: {weight.get('gvw') or 'N/A'}")
                prod_lines.append(f"    Kerb Weight: {weight.get('kerb_weight') or 'N/A'}")
            # Engine
            if any(v for v in engine.values() if v):
                prod_lines.append(f"    Fuel Type: {engine.get('fuel_type') or 'N/A'}")
                prod_lines.append(f"    Power: {engine.get('horsepower') or 'N/A'}")
                prod_lines.append(f"    Torque: {engine.get('torque') or 'N/A'}")
                prod_lines.append(f"    BS Norm: {engine.get('bs_norm') or 'N/A'}")
            # EV specs
            if any(v for v in ev.values() if v):
                prod_lines.append(f"    Battery: {ev.get('battery_capacity') or 'N/A'}")
                prod_lines.append(f"    Range: {ev.get('range') or 'N/A'}")
                prod_lines.append(f"    Motor Power: {ev.get('motor_power') or 'N/A'}")
                prod_lines.append(f"    Charging Time: {ev.get('charging_time') or 'N/A'}")
                prod_lines.append(f"    Fast Charging: {ev.get('fast_charging') or 'N/A'}")
            # Dimensions
            if any(v for v in dims.values() if v):
                prod_lines.append(f"    Length: {dims.get('length') or 'N/A'}")
                prod_lines.append(f"    Wheelbase: {dims.get('wheelbase') or 'N/A'}")
                prod_lines.append(f"    Turning Radius: {dims.get('turning_radius') or 'N/A'}")
            # Performance
            if any(v for v in perf.values() if v):
                prod_lines.append(f"    Top Speed: {perf.get('top_speed') or 'N/A'}")
                prod_lines.append(f"    Mileage: {perf.get('mileage') or 'N/A'}")
                prod_lines.append(f"    Fuel Tank: {perf.get('fuel_tank') or 'N/A'}")
            # Cabin
            if any(v for k, v in cabin.items() if v and k != "safety_features"):
                prod_lines.append(f"    AC: {cabin.get('ac') or 'N/A'}")
                prod_lines.append(f"    GPS: {cabin.get('gps') or 'N/A'}")
                prod_lines.append(f"    Telematics: {cabin.get('telematics') or 'N/A'}")
            # Passenger
            if any(v for v in pax.values() if v):
                prod_lines.append(f"    Passenger Seats: {pax.get('passenger_seats') or 'N/A'}")
                prod_lines.append(f"    Driver Seats: {pax.get('driver_seats') or 'N/A'}")
            # Maintenance
            if any(v for v in maint.values() if v):
                prod_lines.append(f"    Service Interval: {maint.get('service_interval') or 'N/A'}")
                prod_lines.append(f"    Maintenance Cost: {maint.get('maintenance_cost') or 'N/A'}")
            # Dealer
            if dealer.get("dealer_count") or dealer.get("available_states"):
                prod_lines.append(f"    Dealers: {dealer.get('dealer_count') or 'N/A'}")
                prod_lines.append(f"    States: {', '.join(dealer.get('available_states') or []) or 'N/A'}")
            # Market
            if any(v for v in market.values() if v):
                prod_lines.append(f"    Market Share: {market.get('market_share') or 'N/A'}")
                prod_lines.append(f"    Sales Volume: {market.get('sales_volume') or 'N/A'}")
            # Financial
            if any(v for v in fin.values() if v):
                prod_lines.append(f"    TCO: {fin.get('tco') or 'N/A'}")
                prod_lines.append(f"    Cost/km: {fin.get('cost_per_km') or 'N/A'}")
                prod_lines.append(f"    Resale Value: {fin.get('resale_value') or 'N/A'}")
            # Regulatory
            if reg.get("bs6") is not None:
                prod_lines.append(f"    BS6: {reg.get('bs6')}")

            lines.extend(prod_lines)

        return "\n".join(lines)

    def build_comparison_context(self, oem1: str, oem2: str) -> str:
        """Build side-by-side context for two OEMs."""
        ctx1 = self.build_context_for_oem(oem1)
        ctx2 = self.build_context_for_oem(oem2)
        return f"=== {oem1.upper()} ===\n{ctx1}\n\n=== {oem2.upper()} ===\n{ctx2}"


# ══════════════════════════════════════════════════════════════════
# Tavily Search Layer
# ══════════════════════════════════════════════════════════════════

class WebSearcher:
    """Tavily-based live web search for enriching local DB data."""

    _KEYS = [
        ("Parth 1", os.environ.get("TAVILY_API_KEY", "")),
        ("Parth 2", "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"),
        ("ParthD 2", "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"),
        ("ParthM 3", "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"),
        ("Piyush", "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"),
    ]

    def search(self, query: str, max_results: int = 5) -> list[dict]:
        """Execute Tavily search, rotating keys on failure."""
        last_exc = None
        for _, key in self._KEYS:
            if not key:
                continue
            try:
                client = TavilyClient(api_key=key)
                resp = client.search(
                    query=query,
                    search_depth="advanced",
                    max_results=max_results,
                    include_raw_content=False,
                    include_answer=True,
                    exclude_domains=["wikipedia.org"],
                )
                results = resp.get("results", [])
                answer = resp.get("answer", "")
                return [
                    {
                        "title": r.get("title", ""),
                        "url": r.get("url", ""),
                        "content": r.get("content", ""),
                        "answer": answer if i == 0 else "",
                    }
                    for i, r in enumerate(results)
                ]
            except Exception as exc:
                last_exc = exc
                continue
        if last_exc:
            _err("WebSearcher.search", last_exc, {"query": query})
        return []

    def format_results(self, results: list[dict]) -> str:
        """Format search results as a readable context block."""
        if not results:
            return "No web search results available."
        parts = []
        for i, r in enumerate(results, 1):
            content = r.get("content", "")[:1200]
            answer = r.get("answer", "")
            block = f"[Web Source {i}] {r.get('title', '')}\nURL: {r.get('url', '')}"
            if answer and i == 1:
                block += f"\nDirect Answer: {answer}"
            block += f"\nContent: {content}"
            parts.append(block)
        return "\n\n".join(parts)


# ══════════════════════════════════════════════════════════════════
# LLM Layer — Gemini primary, Groq fallback, with retry/backoff
# ══════════════════════════════════════════════════════════════════

_SYSTEM_PROMPT = """You are an expert commercial vehicle (CV) industry analyst and product specialist.
You have deep knowledge about the following 34 OEMs:
ALTIGREEN, ARRIVAL, ASHOK LEYLAND LIMITED, ASHWA MOBILITY, ATUL AUTO,
BLUE ENERGY MOTORS, DAF TRUCKS, DAIMLER INDIA COMMERCIAL VEHICLES PVT LTD,
EINRIDE, EKA MOBILITY, EULER MOTORS PVT LTD, FORCE MOTORS LIMITED,
GREENPOWER MOTOR, ISUZU INDIA, JBM AUTO LIMITED, KINETIC GREEN, LION ELECTRIC,
MONTRA ELECTRIC, NIKOLA, OLECTRA GREENTECH LIMITED, OMEGA SEIKI MOBILITY,
PIAGGIO VEHICLES INDIA, PROTERRA, SCANIA INDIA, SML ISUZU LIMITED, STROM MOTORS,
SWITCH MOBILITY LIMITED, TATA MOTORS LIMITED CV, VAYVE MOBILITY,
VE COMMERCIAL VEHICLES LIMITED, VOLTA TRUCKS, VOLVO BUSES INDIA,
WARDWIZARD INNOVATIONS, XOS TRUCKS.

Answer questions about OEM info, product listings, specs (engine, EV, dimensions,
weight, transmission, chassis), pricing, TCO, comparisons, market analysis,
dealer networks, upcoming models, regulatory (BS6, AIS), and maintenance.
Rules:
- Use provided context first; supplement with your knowledge.
- For comparisons, use tables. Be specific with numbers and model names.
- Say "data not available" rather than guessing.
- Keep answers practical for fleet operators and industry analysts.
"""


def _is_rate_limit(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "429" in msg or "quota" in msg or "rate" in msg or "exhausted" in msg


def _retry_delay(exc: Exception) -> float:
    m = re.search(r"retry.{0,20}(\d+)\.?\d*\s*s", str(exc), re.I)
    if m:
        return min(float(m.group(1)) + 2, 60.0)
    return 30.0


class LLMClient:
    """Unified LLM client.

    Primary:  Gemini 2.0 Flash
    Fallback: Groq llama-3.3-70b-versatile

    Provider attribution suffix is intentionally omitted from responses.
    """

    MAX_RETRIES = 3

    def __init__(self):
        self._gemini_ok = True
        self._history: list[dict] = []

        gemini_key = os.environ.get("GEMINI_API_KEY", "")
        if gemini_key:
            self._gemini_client = genai.Client(api_key=gemini_key)
            self._gemini_model_name = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
            self._gemini_model = True
        else:
            self._gemini_client = None
            self._gemini_model = None
            self._gemini_ok = False

        groq_key = os.environ.get("GROQ_API_KEY", "")
        groq_model = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
        if groq_key:
            self._groq_client = groq_sdk.Groq(api_key=groq_key)
            self._groq_model = groq_model
        else:
            self._groq_client = None
            self._groq_model = None

        if not self._gemini_model and not self._groq_client:
            raise RuntimeError("No LLM provider available. Set GEMINI_API_KEY or GROQ_API_KEY.")

        provider = "Gemini" if self._gemini_ok and self._gemini_model else "Groq"
        print(f"LLM provider: {provider} (Groq fallback: {'yes' if self._groq_client else 'no'})")

    def _gemini_call(self, full_message: str) -> str:
        contents = []
        for t in self._history[-6:]:
            role = "user" if t["role"] == "user" else "model"
            contents.append(
                genai_types.Content(role=role, parts=[genai_types.Part(text=t["content"])])
            )
        contents.append(
            genai_types.Content(role="user", parts=[genai_types.Part(text=full_message)])
        )
        response = self._gemini_client.models.generate_content(
            model=self._gemini_model_name,
            contents=contents,
            config=genai_types.GenerateContentConfig(
                system_instruction=_SYSTEM_PROMPT,
                temperature=0.3,
                max_output_tokens=3000,
            ),
        )
        return response.text.strip()

    def _groq_call(self, user_message: str, context: str) -> str:
        messages = [{"role": "system", "content": _SYSTEM_PROMPT}]
        for t in self._history[-6:]:
            role = "assistant" if t["role"] == "model" else t["role"]
            messages.append({"role": role, "content": t["content"]})

        if context:
            content = (
                f"CONTEXT:\n{'='*50}\n{context}\n{'='*50}\n\nQUESTION: {user_message}"
            )
        else:
            content = user_message
        messages.append({"role": "user", "content": content})

        resp = self._groq_client.chat.completions.create(
            model=self._groq_model,
            messages=messages,
            max_tokens=3000,
            temperature=0.3,
        )
        return resp.choices[0].message.content.strip()

    def chat(self, user_message: str, context: str = "") -> str:
        if context:
            full_message = (
                f"CONTEXT FROM LOCAL DB AND WEB SEARCH:\n"
                f"{'='*50}\n{context}\n{'='*50}\n\n"
                f"USER QUESTION: {user_message}"
            )
        else:
            full_message = user_message

        answer = None

        if self._gemini_ok and self._gemini_model:
            for attempt in range(self.MAX_RETRIES):
                try:
                    answer = self._gemini_call(full_message)
                    break
                except Exception as exc:
                    if _is_rate_limit(exc):
                        delay = _retry_delay(exc)
                        if "per_day" in str(exc).lower() or "free_tier" in str(exc).lower():
                            _err("LLMClient.gemini_call [daily quota]", exc,
                                 {"action": "switching to Groq fallback"})
                            self._gemini_ok = False
                            break
                        if attempt < self.MAX_RETRIES - 1:
                            print(
                                f"  [Gemini rate limit] Retrying in {delay:.0f}s "
                                f"(attempt {attempt+1}/{self.MAX_RETRIES})...",
                                flush=True,
                            )
                            time.sleep(delay)
                        else:
                            _err("LLMClient.gemini_call [max retries]", exc)
                            self._gemini_ok = False
                    else:
                        _err("LLMClient.gemini_call", exc, {"attempt": attempt})
                        break

        if answer is None and self._groq_client:
            for attempt in range(self.MAX_RETRIES):
                try:
                    answer = self._groq_call(user_message, context)
                    break
                except Exception as exc:
                    if _is_rate_limit(exc):
                        delay = _retry_delay(exc)
                        if attempt < self.MAX_RETRIES - 1:
                            print(f"  [Groq rate limit] Retrying in {delay:.0f}s...", flush=True)
                            time.sleep(delay)
                        else:
                            _err("LLMClient.groq_call [max retries]", exc)
                    else:
                        _err("LLMClient.groq_call", exc, {"attempt": attempt})
                        break

        if answer is None:
            return "[Error] All LLM providers failed. Check error JSON above."

        self._history.append({"role": "user", "content": user_message})
        self._history.append({"role": "model", "content": answer})

        # No provider attribution suffix.
        return answer

    def reset_history(self):
        self._history.clear()
        self._gemini_ok = True
        print("  [History cleared, Gemini re-enabled]")


class IntentDetector:
    """Lightweight rule-based intent classifier."""

    _COMPARE = re.compile(r"\bvs\b|\bversus\b|\bcompare\b|\bcomparison\b|\bdifference\b", re.I)
    _EV = re.compile(
        r"\belectric\b|\bev\b|\bbattery\b|\bcharging\b|\brange\b|\bzero.?emission\b", re.I
    )
    _SPECS = re.compile(
        r"\bspec\b|\bspecification\b|\bpayload\b|\bgvw\b|\bengine\b|\bhorsepower\b|\btorque\b|\bdimension\b|\bweight\b|\bpower\b|\brange\b",
        re.I,
    )
    _PRICE = re.compile(
        r"\bprice\b|\bcost\b|\btco\b|\bemi\b|\bfinance\b|\bwarranty\b|\bresale\b|\broi\b|\bcost.per.km\b",
        re.I,
    )
    _LIST = re.compile(
        r"\blist\b|\bshow\b|\bwhat\b.*\bmodels?\b|\bportfolio\b|\bcatalog\b|\brange\b.*\bmodels?\b|\bproducts?\b|\btrucks?\b|\bbuses?\b|\bvehicles?\b",
        re.I,
    )
    _UPCOMING = re.compile(r"\bupcoming\b|\bnew\s+model\b|\blaunch\b|\b202[56]\b|\bfuture\b|\bannounce\b", re.I)
    _MARKET = re.compile(r"\bmarket\s+share\b|\bsales\b|\bsegment\b|\bindustry\b|\bgrowth\b|\bcompetitor\b|\btend\b|\btrend\b", re.I)
    _OEM_INFO = re.compile(r"\bfounded\b|\bheadquarter\b|\bceo\b|\bemployee\b|\brevenue\b|\bowner\b|\bparent\b|\bstock\b|\bhistory\b|\babout\b", re.I)
    _DEALER = re.compile(r"\bdealer\b|\bservice.cent(er|re)\b|\bstates?\b|\bavailable\b", re.I)

    def detect(self, query: str) -> dict:
        return {
            "compare": bool(self._COMPARE.search(query)),
            "ev": bool(self._EV.search(query)),
            "specs": bool(self._SPECS.search(query)),
            "price": bool(self._PRICE.search(query)),
            "list": bool(self._LIST.search(query)),
            "upcoming": bool(self._UPCOMING.search(query)),
            "market": bool(self._MARKET.search(query)),
            "oem_info": bool(self._OEM_INFO.search(query)),
            "dealer": bool(self._DEALER.search(query)),
            "oems_mentioned": self._extract_oems(query),
            "raw_query": query,
        }

    def _extract_oems(self, query: str) -> list[str]:
        q_lower = query.lower()
        found = []
        for alias, canonical in sorted(OEM_ALIASES.items(), key=lambda x: -len(x[0])):
            if alias in q_lower and canonical not in found:
                found.append(canonical)
        return found


class CVChatbot:
    """Main orchestrator: intent → DB → web → LLM → answer."""

    _MAX_DB_CTX_CHARS = 6000
    _MAX_WEB_CTX_CHARS = 4000

    def __init__(self):
        print("  Loading local database...", end=" ", flush=True)
        self.db = LocalDB()
        print(
            f"OK ({len(self.db.get_all_oems())} OEMs, "
            f"{sum(len(o.get('products', [])) for o in self.db.get_all_oems())} products)"
        )

        print("  Initializing LLM client...", end=" ", flush=True)
        try:
            self.llm = LLMClient()
        except Exception as e:
            _err("CVChatbot.__init__ (LLM)", e)
            self.llm = None

        self.searcher = WebSearcher()
        self.detector = IntentDetector()

    def answer(self, query: str) -> str:
        try:
            intent = self.detector.detect(query)
            oems_mentioned = intent["oems_mentioned"]

            db_context = self._build_db_context(intent, oems_mentioned)
            db_context = db_context[: self._MAX_DB_CTX_CHARS]

            web_query = self._build_web_query(intent, oems_mentioned, query)
            web_results = []
            if web_query:
                web_results = self.searcher.search(web_query, max_results=5)
            web_context = self.searcher.format_results(web_results)
            web_context = web_context[: self._MAX_WEB_CTX_CHARS]

            combined_context = ""
            if db_context:
                combined_context += f"LOCAL DATABASE:\n{db_context}\n\n"
            if web_results:
                combined_context += f"LIVE WEB DATA:\n{web_context}"

            if not self.llm:
                return "[Error] LLM not initialized. Check API keys in .env"

            return self.llm.chat(query, context=combined_context)

        except Exception as e:
            _err("CVChatbot.answer", e, {"query": query[:300]})
            return f"[Error] {type(e).__name__}: {e}"

    def _build_db_context(self, intent: dict, oems_mentioned: list[str]) -> str:
        parts = []

        if intent["compare"] and len(oems_mentioned) >= 2:
            parts.append(self.db.build_comparison_context(oems_mentioned[0], oems_mentioned[1]))
        elif oems_mentioned:
            for oem_name in oems_mentioned[:2]:
                if intent["ev"]:
                    ev_products = self.db.get_ev_products(oem_name)
                    parts.append(self.db.build_context_for_oem(oem_name))
                    if ev_products:
                        parts.append(
                            f"\n[EV Products for {oem_name}]: "
                            + json.dumps([p.get("model_name") for p in ev_products])
                        )
                else:
                    parts.append(self.db.build_context_for_oem(oem_name))
        elif intent["market"] or not oems_mentioned:
            summary_lines = ["All OEMs in database:"]
            for oem in self.db.get_all_oems():
                n_products = len(oem.get("products", []))
                cats = list({p.get("category", "") for p in oem.get("products", []) if p.get("category")})
                summary_lines.append(
                    f"  {oem.get('name')} — {n_products} products | Categories: {', '.join(cats) or 'N/A'}"
                )
            parts.append("\n".join(summary_lines))

        return "\n\n".join(parts) if parts else ""

    def _build_web_query(self, intent: dict, oems_mentioned: list[str], raw_query: str) -> str:
        oem_str = " ".join(oems_mentioned[:2]) if oems_mentioned else ""

        if intent["compare"] and len(oems_mentioned) >= 2:
            return f"{oems_mentioned[0]} vs {oems_mentioned[1]} commercial vehicle comparison specifications India 2025"
        if intent["upcoming"]:
            return f"{oem_str} new model launch 2025 2026 commercial vehicle electric truck bus India"
        if intent["ev"] and oem_str:
            return f"{oem_str} electric vehicle EV truck bus specifications range charging India 2025"
        if intent["specs"] and oem_str:
            return f"{oem_str} commercial vehicle specifications payload GVW engine India 2025"
        if intent["price"] and oem_str:
            return f"{oem_str} commercial vehicle price ex-showroom TCO cost India 2025"
        if intent["market"]:
            return f"commercial vehicle market India 2025 segment share {oem_str} sales"
        if oem_str:
            return f"{oem_str} commercial vehicle product portfolio India 2025 trucks buses"
        return f"{raw_query} commercial vehicle India 2025"

    def reset(self):
        if self.llm:
            self.llm.reset_history()
        print("  Conversation history cleared.")


BANNER = """
╔══════════════════════════════════════════════════════════════════╗
║        OEM Product Portfolio Intelligence Chatbot               ║
║        Covering 34 Commercial Vehicle OEMs worldwide            ║
╠══════════════════════════════════════════════════════════════════╣
║  Commands:  exit / quit  →  stop                                ║
║             reset        →  clear conversation history          ║
║             oems         →  list all covered OEMs               ║
║             help         →  show example queries                ║
╚══════════════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
Example queries you can ask:

  OEM Information:
  ► Who is Ashok Leyland? / Tell me about Euler Motors
  ► When was JBM Auto founded? / Where is Olectra headquartered?

  Product Listings:
  ► Show all electric trucks by Ashok Leyland
  ► What buses does Tata Motors offer?
  ► List Piaggio's SCV product range

  Technical Specs:
  ► What is the payload capacity of Euler HiLoad EV?
  ► Battery range of Olectra's electric bus?
  ► Engine specs of Force Motors trucks

  Comparisons:
  ► Compare Ashok Leyland vs Tata Motors on HCV trucks
  ► Olectra vs JBM Auto for electric buses — specs and price
  ► Which OEM has better EV range — Euler or Altigreen?

  Market & Financial:
  ► Which OEM has the highest market share in Indian HCV segment?
  ► TCO comparison: diesel vs electric trucks India
  ► EV readiness of Indian commercial vehicle OEMs

  Upcoming:
  ► What new models is Ashok Leyland launching in 2025?
  ► Upcoming EV trucks from Tata Motors
"""


def run():
    print(BANNER)
    print("Initializing...\n")

    try:
        bot = CVChatbot()
    except Exception as e:
        _err("run (CVChatbot init)", e)
        print("\nFailed to initialize chatbot. Check errors above.")
        return

    print("\nReady! Type your question below.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nBye!")
            break

        if not user_input:
            continue

        cmd = user_input.lower()

        if cmd in ("exit", "quit", "q"):
            print("Bye!")
            break
        if cmd == "reset":
            bot.reset()
            print("Agent: Conversation history cleared.\n")
            continue
        if cmd == "oems":
            print("\nAgent: Covered OEMs:")
            for i, oem in enumerate(KNOWN_OEMS, 1):
                print(f"  {i:2}. {oem}")
            print()
            continue
        if cmd == "help":
            print(HELP_TEXT)
            continue

        print("\nAgent: Thinking...", flush=True)
        t0 = time.time()
        response = bot.answer(user_input)
        elapsed = time.time() - t0

        print(f"\nAgent:\n{response}")
        print(f"\n  [Response in {elapsed:.1f}s]\n")


if __name__ == "__main__":
    run()


```
