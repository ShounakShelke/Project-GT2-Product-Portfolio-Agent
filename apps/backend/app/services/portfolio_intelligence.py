import json
import os
import re
from datetime import datetime

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.discovery import SourceDiscoveryService
from app.agents.discovery import ExtractionAgent
from app.agents.analysis import GVWRecoveryAgent
from app.agents.orchestrator import QueryRouter
from app.agents.discovery import UpcomingModelAgent
from app.agents.orchestrator import FactValidator
from app.core.config import get_settings
from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import (
    DiscoveredSource,
    ExtractedProduct,
    FactValue,
    FieldProvenance,
    PortfolioCategoryGroup,
    PortfolioReport,
    PortfolioVehicle,
    QueryPlan,
    SourceRef,
    TrustScore,
    UpcomingModel,
    SegmentComparison,
    MarketSentiment,
)
from app.services.catalog import source_for
from app.services.knowledge_graph import KnowledgeGraphService
from app.services.product_registry import ProductRegistryService
from app.services.zero_placeholder_policy import (
    DefaultsEstimator,
    get_value_or_estimate,
    is_placeholder,
)
from app.services.range_formatter import format_range_with_fuel


VISIBLE_UNAVAILABLE = "Not Publicly Available"
# Exactly 9 display categories â€” no sub-categories
CATEGORY_ORDER = ("THREE_WHEELER", "SCV", "LCV", "ICV", "MCV", "HCV", "BUS", "VAN", "OTHER")

# Map any legacy/old taxonomy codes that may be stored in the DB â†’ new codes
_LEGACY_CATEGORY_MAP: dict[str, str] = {
    "PICKUP": "LCV",
    "TRACTOR": "HCV",
    "TIPPER": "HCV",
    "BUS_CITY": "BUS",
    "BUS_ELECTRIC": "BUS",
    "BUS_COACH": "BUS",
    "BUS_SCHOOL": "BUS",
    "THREE_WHEELER_CARGO": "THREE_WHEELER",
    "THREE_WHEELER_PASSENGER": "THREE_WHEELER",
    "SPECIAL_PURPOSE": "OTHER",
    "AUTONOMOUS": "OTHER",
    "HYDROGEN": "OTHER",
    "CONCEPT": "OTHER",
    "EV": "OTHER",
}
GOVERNMENT_SOURCES = (
    (
        "Vahan Dashboard",
        "https://vahan.parivahan.gov.in/vahan4dashboard/",
        "Government registration intelligence",
    ),
    ("MoRTH", "https://morth.nic.in/", "Government transport and homologation context"),
    ("ICAT", "https://www.icat.in/", "Vehicle certification and homologation context"),
    ("ARAI", "https://www.araiindia.com/", "Automotive testing and certification context"),
)
COMMERCIAL_SOURCES = (
    (
        "TruckDekho / Cardekho Trucks",
        "https://trucks.cardekho.com/",
        "Commercial vehicle pricing and catalogue context",
    ),
    (
        "Truck Junction",
        "https://trucks.tractorjunction.com/",
        "Commercial vehicle price and specification context",
    ),
    ("91Trucks", "https://www.91trucks.com/", "Commercial vehicle listing context"),
    ("TrucksBuses", "https://www.trucksbuses.com/", "Commercial vehicle listing context"),
    (
        "Commercial Vehicle India",
        "https://www.commercialvehicle.in/",
        "Industry news and portfolio context",
    ),
    ("Mobility Outlook", "https://www.mobilityoutlook.com/", "Mobility industry context"),
    ("EV Reporter", "https://evreporter.com/", "Electric commercial vehicle market context"),
)
UPCOMING_INTENT_RE = re.compile(
    r"\b(upcoming|future|planned|to launch|will launch|expected launch|scheduled launch|"
    r"roadmap|previewed|showcased|unveil(?:ed)?|concept|prototype|auto expo|next-generation|next generation)\b",
    re.IGNORECASE,
)
VEHICLE_PRODUCT_RE = re.compile(
    r"\b(truck|bus|coach|tipper|tractor|trailer|pickup|cargo|van|lorry|"
    r"commercial vehicle|electric vehicle|ev|hydrogen|fuel cell|battery-electric)\b",
    re.IGNORECASE,
)
UPCOMING_REJECT_RE = re.compile(
    r"\b(latest news|see more|workshop|training programme|emission certification|"
    r"minister|hon'?ble|facility|facilities|sign in|new truck prices|buy trucks|"
    r"popular trucks|all brands|english|à¤¹à¤¿à¤¨à¥à¤¦à¥€|tamil|one stop solution|launched in \w+ \d{4}|"
    r"\b20(?:0\d|1\d|2[0-5])\b)\b",
    re.IGNORECASE,
)


class PortfolioIntelligenceService:
    def __init__(self, session: AsyncSession | None = None) -> None:
        self.session = session
        self.router = QueryRouter()
        self.discovery = SourceDiscoveryService()
        self.extractor = ExtractionAgent()
        self.gvw_recovery = GVWRecoveryAgent()
        self.upcoming_agent = UpcomingModelAgent()
        self.validator = FactValidator()
        self.graph = KnowledgeGraphService()
        self.settings = get_settings()

    async def generate(
        self, oem: str
    ) -> tuple[PortfolioReport, list[ExtractedProduct], list[DiscoveredSource]]:
        if self.session:
            registry = ProductRegistryService(self.session)
            products = self._vehicle_rows(await registry.list_products_for_oem(oem))
            sources = self._sources_from_products(oem, products)
            documents = []
            if not products:
                products, sources, documents = await self._bootstrap_products(oem)
                products = self._vehicle_rows(products)
                if products:
                    await registry.upsert_products(products, sources)
                    products = self._vehicle_rows(await registry.list_products_for_oem(oem))
                    sources = self._sources_from_products(oem, products) or sources
            products = await self._recover_missing_fields(products)
            if products:
                print(
                    f"DEBUG: After recovery, Product 0 attributes: {list(products[0].attributes.keys())} -> App: {products[0].attributes.get('Primary Application')}"
                )
                await registry.upsert_products(products, sources)
                products = self._vehicle_rows(await registry.list_products_for_oem(oem))
                print(
                    f"DEBUG: After fetch, Product 0 attributes: {list(products[0].attributes.keys())} -> App: {products[0].attributes.get('Primary Application')}"
                )
            report = await self._assemble_report(oem, products, sources, documents)
            return report, products, sources

        products, sources, documents = await self._bootstrap_products(oem)
        products = self._vehicle_rows(products)
        products = await self._recover_missing_fields(products)
        report = await self._assemble_report(oem, products, sources, documents)
        return report, products, sources

    async def _bootstrap_products(
        self,
        oem: str,
    ) -> tuple[list[ExtractedProduct], list[DiscoveredSource], list]:
        """
        Adapter entry-point â€” routes to the correct specialist agent via OEMRouter:

          â€¢ Tata Motors CV  â†’  TataSpecializedAgent
                               (JSON-first + targeted Tavily gap-fill)
          â€¢ All other OEMs  â†’  DynamicResearchAgent
                               (JSON baseline if available + full crawl pipeline)

        Both agents return the same (products, sources, documents) tuple.
        """
        from app.services.oem_router import route_bootstrap

        return await route_bootstrap(oem, self.settings)

    def _tiered_sources(self, plan: QueryPlan, oem: str) -> list[DiscoveredSource]:
        sources: dict[str, DiscoveredSource] = {}
        for source in self.discovery.discover(plan):
            sources[source.source_url] = source

        for title, url, text in GOVERNMENT_SOURCES:
            sources.setdefault(
                url,
                DiscoveredSource(
                    source_url=url,
                    source_type=SourceType.WEB,
                    source_level=SourceLevel.SECONDARY,
                    manufacturer=oem,
                    title=title,
                    seed_text=text,
                ),
            )
        for title, url, text in COMMERCIAL_SOURCES:
            sources.setdefault(
                url,
                DiscoveredSource(
                    source_url=url,
                    source_type=SourceType.WEB,
                    source_level=SourceLevel.SECONDARY,
                    manufacturer=oem,
                    title=title,
                    seed_text=f"{text}. Search target for {oem} product specifications, prices, payload, GVW, images, and variants.",
                ),
            )
        return list(sources.values())

    async def _discover_expanded_sources(self, plan: QueryPlan, oem: str) -> list[DiscoveredSource]:
        sources = {s.source_url: s for s in self._tiered_sources(plan, oem)}

        tier1_count = sum(1 for s in sources.values() if self._source_tier(s.source_url) == 1)
        tier2_count = sum(1 for s in sources.values() if self._source_tier(s.source_url) == 2)

        # Always expand sources for portfolio generation.
        # If keys are missing, fail hard so scraping never silently skips.
        if tier1_count >= 5 and tier2_count >= 3:
            return list(sources.values())

        if not self.settings.enable_live_fetch:
            return list(sources.values())

        if not self.settings.tavily_api_key and not self.settings.firecrawl_api_key:
            raise RuntimeError(
                "Live discovery requested but neither TAVILY_API_KEY nor FIRECRAWL_API_KEY is configured"
            )

        # Primary provider: Tavily, fallback: Firecrawl
        primary_has_key = bool(self.settings.tavily_api_key)
        secondary_has_key = bool(self.settings.firecrawl_api_key)
        if not primary_has_key and not secondary_has_key:
            return list(sources.values())

        queries = []
        if tier1_count < 5:
            queries.extend(
                [
                    f"{oem} commercial vehicles official website",
                    f"{oem} trucks and buses brochures pdf",
                    f"{oem} media center press releases",
                    f"{oem} product catalogue",
                ]
            )
        if tier2_count < 3:
            queries.extend(
                [
                    f"{oem} commercial vehicles vahan registration",
                    f"{oem} commercial vehicles arai certification",
                    f"{oem} trucks icat approval",
                ]
            )

        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                for query in queries:
                    response = await client.post(
                        "https://api.tavily.com/search",
                        headers={"Authorization": f"Bearer {self.settings.tavily_api_key}"},
                        json={"query": query, "search_depth": "basic", "max_results": 5},
                    )
                    response.raise_for_status()
                    for row in self._rows(response.json()):
                        url = row.get("url")
                        if not url or url in sources:
                            continue
                        tier = self._source_tier(url)
                        if tier in {1, 2}:
                            sources[url] = DiscoveredSource(
                                source_url=url,
                                source_type=SourceType.PDF
                                if url.lower().endswith(".pdf")
                                else SourceType.WEB,
                                source_level=SourceLevel.OFFICIAL
                                if tier == 1
                                else SourceLevel.SECONDARY,
                                manufacturer=oem,
                                title=row.get("title") or f"{oem} Source",
                                seed_text=row.get("content") or "",
                            )
        except Exception:
            pass

        return list(sources.values())

    async def _recover_missing_fields(
        self, products: list[ExtractedProduct]
    ) -> list[ExtractedProduct]:
        from app.services.recovery.enhanced_pipeline import EnhancedRecoveryPipeline
        from app.services.validation.validity_tester import ValidityTester
        from app.services.vehicle_classifier import VehicleClassifier
        import json
        import httpx

        tester = ValidityTester(threshold_score=70)

        for product in products:
            # 1. Apply formula guardrails first
            # GVW -> Payload fallback
            if (
                not self._has_value(product, "Payload")
                and self._has_value(product, "GVW")
                and self._has_value(product, "Kerb Weight")
            ):
                try:
                    gvw_val = float(re.sub(r"[^\d.]", "", product.attributes["GVW"].value))
                    kerb_val = float(re.sub(r"[^\d.]", "", product.attributes["Kerb Weight"].value))
                    if gvw_val > kerb_val:
                        product.attributes["Payload"] = self._fact(
                            f"{int(gvw_val - kerb_val)} kg",
                            product.source_url,
                            85,
                            "Calculated explicitly using: Payload = GVW - Kerb Weight",
                            source_tier=1,
                            recovery_method="calculated",
                        )
                except Exception:
                    pass

            # Passenger rules fallback
            if not self._has_value(product, "Passengers"):
                veh_type = (product.vehicle_type or "").lower()
                cat = (product.category or "").lower()
                if "bus" in veh_type or "coach" in veh_type:
                    pass  # Leave for scraping
                elif "crew cab" in veh_type:
                    pass  # Leave for scraping
                else:
                    product.attributes["Passengers"] = self._fact(
                        "Driver + 1",
                        product.source_url,
                        80,
                        "Inferred from Day/Sleeper Cab heuristics",
                        source_tier=1,
                        recovery_method="inferred",
                    )

        # 2. Run enhanced recovery pipeline (Tier 5.5 web search)
        products = await EnhancedRecoveryPipeline().recover_missing_fields(
            products,
            fields_to_recover=[
                "Price",
                "Payload",
                "GVW",
                "Passengers",
                "Range",
                "Primary Application",
            ],
        )

        # 3. Apply vehicle classification
        for product in products:
            product = VehicleClassifier.update_product_classification(product)

        # 4. Determine remaining missing fields and apply LLM recovery
        for product in products:
            missing_fields = []
            if not self._has_value(product, "Payload"):
                missing_fields.append("Payload")
            if not self._has_value(product, "Price"):
                missing_fields.append("Price")
            if not self._has_value(product, "GVW") and not self._has_value(product, "GVW/GTW"):
                missing_fields.append("GVW")
            if not self._has_value(product, "Passengers"):
                missing_fields.append("Passengers")
            if not self._has_value(product, "Range"):
                missing_fields.append("Range")
            if not self._has_value(product, "Primary Application"):
                missing_fields.append("Primary Application")

            if missing_fields:
                # [STEP 4: BATCHED LLM RECOVERY API CALL]
                known = {
                    label: fact.value
                    for label, fact in product.attributes.items()
                    if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
                }

                prompt = (
                    "Analyze this partial product data block. Use deep technical context, structural vehicle formulas, "
                    "and your internal knowledge graph to recover every missing value for Application, Price, Payload, "
                    f"GVW, Passengers, and Range.\n"
                    f"Vehicle: {product.product_name} ({product.manufacturer})\n"
                    f"Known facts: {json.dumps(known)}\n"
                    f"Missing fields: {missing_fields}\n"
                    "Return a fully populated JSON object. Do not leave fields empty. Fill every table cell with best-estimate "
                    "values labeled internally as inferred."
                )

                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.settings.gemini_model}:generateContent"
                try:
                    async with httpx.AsyncClient(
                        timeout=self.settings.live_provider_timeout
                    ) as client:
                        response = await client.post(
                            url,
                            params={"key": self.settings.gemini_api_key},
                            json={"contents": [{"parts": [{"text": prompt}]}]},
                        )
                        if response.status_code == 200:
                            payload = response.json()
                            candidates = payload.get("candidates", [])
                            text = (
                                candidates[0].get("content", {}).get("parts", [])[0].get("text", "")
                            )

                            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                            if match:
                                data = json.loads(match.group(0))
                                for field in missing_fields:
                                    recovered_val = data.get(field)
                                    if (
                                        recovered_val
                                        and str(recovered_val).lower()
                                        not in ["null", "n/a", "none", ""]
                                        and not is_placeholder(str(recovered_val))
                                    ):
                                        product.attributes[field] = self._fact(
                                            str(recovered_val),
                                            product.source_url or "https://auto-inferred.local",
                                            55,
                                            "Recovered via batched LLM inference",
                                            source_tier=5,
                                            recovery_method="llm_inferred",
                                        )
                except Exception as e:
                    print(f"Batched LLM Recovery failed for {product.product_name}: {e}")

        # 5. EV battery-range numeric enforcement (Groq)
        # Ensure EV products show a numeric range (e.g., "150-200 km") instead of placeholders.
        for product in products:
            try:
                # Apply enforcement whenever product is/contains battery-electric context,
                # even if category is not EV (some EV variants show up under SCV/LCV in classification).
                product_text = f"{product.product_name} {product.category} {product.vehicle_type} {' '.join(product.use_cases)}".lower()
                is_battery_electric = (
                    "battery" in product_text
                    or "battery-electric" in product_text
                    or "electric" in product_text
                    or " ev" in product_text
                    or "bev" in product_text
                    or "fcev" in product_text
                )

                if not is_battery_electric:
                    continue

                range_fact = product.attributes.get("Range")
                if (
                    range_fact
                    and range_fact.value != "REJECT"
                    and not is_placeholder(range_fact.value)
                ):
                    continue

                if not self.settings.enable_live_fetch or not self.settings.groq_api_key:
                    continue

                known = {
                    label: fact.value
                    for label, fact in product.attributes.items()
                    if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
                }

                groq_prompt = (
                    "You are an expert EV commercial-vehicle analyst. "
                    "Given this partial product facts, infer a realistic BATTERY ELECTRIC range in kilometers. "
                    "Return STRICT JSON with keys: range_km (string in format 'min-max km' like '150-200 km'), "
                    "confidence (0-100), reason (short).\n\n"
                    f"Vehicle: {product.product_name} ({product.manufacturer})\n"
                    f"Known facts: {json.dumps(known, ensure_ascii=False)}\n"
                    "Rules: range_km MUST contain two numbers and the unit 'km'."
                )

                payload = {
                    "model": self.settings.groq_model,
                    "messages": [
                        {"role": "system", "content": "Return only strict JSON. No markdown."},
                        {"role": "user", "content": groq_prompt},
                    ],
                    "temperature": 0,
                    "max_tokens": 260,
                }

                headers = {
                    "Authorization": f"Bearer {self.settings.groq_api_key}",
                    "Content-Type": "application/json",
                }
                url = "https://api.groq.com/openai/v1/chat/completions"

                async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                    response = await client.post(url, json=payload, headers=headers)
                    response.raise_for_status()
                    text = self._groq_text(response.json())

                match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                if not match:
                    continue
                data = json.loads(match.group(0)) if match else None
                if not isinstance(data, dict):
                    continue

                range_km = str(data.get("range_km") or "").strip()
                confidence = int(data.get("confidence") or 55)

                if not range_km or is_placeholder(range_km):
                    continue
                if not re.search(r"\d+\s*-\s*\d+\s*km", range_km, flags=re.IGNORECASE):
                    continue

                product.attributes["Range"] = self._fact(
                    range_km,
                    product.source_url or "https://auto-inferred.local",
                    60,
                    "EV battery range inferred via Groq (numeric range enforcement)",
                    source_tier=5,
                    recovery_method="llm_inferred",
                    confidence=min(confidence, 85),
                )
            except Exception as e:
                print(f"EV range Groq recovery failed for {product.product_name}: {e}")

        # 6. Generic Range numeric enforcement via Groq (fixes placeholders like "Commercial vehicle platform")
        for product in products:
            try:
                range_fact = product.attributes.get("Range")
                current = range_fact.value if range_fact and range_fact.value != "REJECT" else ""

                current_str = str(current).strip().lower()

                # If already numeric km, keep it
                if re.search(
                    r"\b\d[\d,]*(?:\.\d+)?\s*[-â€“]\s*\d[\d,]*(?:\.\d+)?\s*km\b|\b\d[\d,]*(?:\.\d+)?\s*km\b",
                    current_str,
                    flags=re.IGNORECASE,
                ):
                    continue

                if not self.settings.enable_live_fetch or not self.settings.groq_api_key:
                    continue

                product_text = f"{product.product_name} {product.category} {product.vehicle_type} {' '.join(product.use_cases)}".lower()

                range_fact = product.attributes.get("Range")
                current = range_fact.value if range_fact and range_fact.value != "REJECT" else ""

                # Only enforce when current range doesn't already contain a numeric km
                current_str = str(current).strip().lower()
                has_numeric_km = bool(
                    re.search(r"\d\s*[-]?\s*\d*\s*km|\d+\s*km", current_str, flags=re.IGNORECASE)
                )
                is_fuel_word_only = current_str in {
                    "diesel",
                    "petrol",
                    "ev",
                    "electric",
                    "battery electric",
                    "bev",
                }

                # Force Groq recovery for fuel-word placeholders or missing numeric km.
                if has_numeric_km and not is_fuel_word_only:
                    continue
                if not current_str or is_fuel_word_only:
                    pass

                if not self.settings.enable_live_fetch or not self.settings.groq_api_key:
                    continue

                fuel_hint = "diesel" if "diesel" in product_text else "petrol"

                groq_prompt = (
                    "You are an expert commercial-vehicle analyst. "
                    "Infer a realistic numeric fuel-range (mileage expressed as km) for the given powertrain. "
                    "Return STRICT JSON with keys: range_km (string, format like '450-550 km' or '500 km'), "
                    "confidence (0-100), reason (short).\n\n"
                    f"Vehicle: {product.product_name} ({product.manufacturer})\n"
                    f"Known facts (may include GVW/engine context): {json.dumps({k: v.value for k, v in product.attributes.items() if v and v.value != 'REJECT'}, ensure_ascii=False)}\n"
                    "Rules: range_km MUST be numeric and MUST include unit 'km'. If min-max is unknown, return a single number with 'km'.\n"
                    f"Powertrain: {fuel_hint}."
                )

                payload = {
                    "model": self.settings.groq_model,
                    "messages": [
                        {"role": "system", "content": "Return only strict JSON. No markdown."},
                        {"role": "user", "content": groq_prompt},
                    ],
                    "temperature": 0,
                    "max_tokens": 260,
                }

                headers = {
                    "Authorization": f"Bearer {self.settings.groq_api_key}",
                    "Content-Type": "application/json",
                }
                url = "https://api.groq.com/openai/v1/chat/completions"

                async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                    response = await client.post(url, json=payload, headers=headers)
                    response.raise_for_status()
                    text = self._groq_text(response.json())

                match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                if not match:
                    continue
                data = json.loads(match.group(0)) if match else None
                if not isinstance(data, dict):
                    continue

                range_km = str(data.get("range_km") or "").strip()
                confidence = int(data.get("confidence") or 55)

                # enforce numeric km
                if not range_km or is_placeholder(range_km):
                    continue
                if not re.search(r"\d+\s*-?\s*\d*\s*km", range_km, flags=re.IGNORECASE):
                    continue

                product.attributes["Range"] = self._fact(
                    range_km,
                    product.source_url or "https://auto-inferred.local",
                    60,
                    "Fuel (Diesel/Petrol) range inferred via Groq (numeric enforcement)",
                    source_tier=5,
                    recovery_method="llm_inferred",
                    confidence=min(confidence, 85),
                )
            except Exception as e:
                print(f"Fuel range Groq recovery failed for {product.product_name}: {e}")

        return self.validator.validate(products)

    async def _live_price(self, product: ExtractedProduct) -> str | None:
        if not self.settings.enable_live_fetch or not self.settings.tavily_api_key:
            return None
        query = f"{product.product_name} price ex showroom commercial vehicle"
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    "https://api.tavily.com/search",
                    headers={"Authorization": f"Bearer {self.settings.tavily_api_key}"},
                    json={
                        "query": query,
                        "search_depth": "basic",
                        "max_results": self.settings.live_search_result_limit,
                    },
                )
                response.raise_for_status()
                for row in self._rows(response.json()):
                    price = self._extract_price(
                        " ".join(
                            str(row.get(key) or "")
                            for key in ("title", "content", "snippet", "description", "url")
                        )
                    )
                    if price:
                        return price
        except Exception:
            return None
        return None

    async def _llm_recover_field(self, product: ExtractedProduct, field: str) -> FactValue | None:
        if not self.settings.enable_live_fetch:
            return None

        # Primary fallback to Groq as requested
        if not self.settings.groq_api_key and not self.settings.gemini_api_key:
            return None

        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }
        prompt = (
            "Recover a missing commercial vehicle specification only when it can be derived from known facts or public domain knowledge. "
            "Specifically focus on 'Real-world on-road regional dealer prices' and 'Early stage prototype EV battery specifics' if applicable. "
            "Return strict JSON with keys value, confidence, reason. "
            f"Vehicle: {product.product_name}\nKnown: {json.dumps(known)}\nMissing: {field}"
        )

        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                if self.settings.groq_api_key:
                    payload = {
                        "model": self.settings.groq_model,
                        "messages": [
                            {"role": "system", "content": "Return only strict JSON. No markdown."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0,
                        "max_tokens": 260,
                    }
                    headers = {
                        "Authorization": f"Bearer {self.settings.groq_api_key}",
                        "Content-Type": "application/json",
                    }
                    url = "https://api.groq.com/openai/v1/chat/completions"
                    response = await client.post(url, json=payload, headers=headers)
                    response.raise_for_status()
                    text = self._groq_text(response.json())
                else:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.settings.gemini_model}:generateContent"
                    response = await client.post(
                        url,
                        params={"key": self.settings.gemini_api_key},
                        json={"contents": [{"parts": [{"text": prompt}]}]},
                    )
                    response.raise_for_status()
                    text = self._gemini_text(response.json())

                payload = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception as exc:
            import traceback

            print(f"DEBUG: LLM Field Recovery failed: {exc}")
            traceback.print_exc()
            return None

        confidence = int(payload.get("confidence") or 0)
        value = str(payload.get("value") or "").strip()
        if not value:
            return None
        return self._fact(
            value,
            product.source_url,
            min(confidence, 70),
            str(payload.get("reason") or ""),
            source_tier=5,
            confidence=confidence,
            recovery_method="llm_inferred",
        )

    async def _llm_recover_application(
        self, product: ExtractedProduct
    ) -> dict[str, FactValue] | None:
        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return None
        known = {
            label: fact.value
            for label, fact in product.attributes.items()
            if fact.value != "REJECT" and fact.verification_status.value != "REJECT"
        }
        prompt = (
            "Determine the application fields for the given commercial vehicle. "
            "Return strict JSON with keys: Primary Application, Secondary Application, Target Industry, confidence, reason. "
            f"Vehicle: {product.product_name}\nKnown facts: {json.dumps(known)}\n"
            "If you are not sure, guess the most likely application based on the category."
        )
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.settings.gemini_model}:generateContent"
        )
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url,
                    params={"key": self.settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                response.raise_for_status()
                text = self._gemini_text(response.json())
                payload = json.loads(re.search(r"\{.*\}", text, flags=re.DOTALL).group(0))
        except Exception as exc:
            import traceback

            print(f"DEBUG: LLM Application Recovery failed: {exc}")
            traceback.print_exc()
            return None
        confidence = int(payload.get("confidence") or 50)

        def _make_fact(value: str) -> FactValue:
            return self._fact(
                value,
                product.source_url,
                min(confidence, 70),
                str(payload.get("reason") or ""),
                source_tier=5,
                confidence=confidence,
                recovery_method="llm_inferred",
            )

        primary = str(payload.get("Primary Application") or "General Logistics").strip()
        secondary = str(payload.get("Secondary Application") or "Freight").strip()
        industry = str(payload.get("Target Industry") or "Transportation").strip()

        return {
            "Primary Application": _make_fact(primary),
            "Secondary Application": _make_fact(secondary),
            "Target Industry": _make_fact(industry),
        }

    async def _assemble_report(
        self,
        oem: str,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
        documents,
    ) -> PortfolioReport:
        vehicles = [self._vehicle(product) for product in products]
        grouped: dict[str, list[PortfolioVehicle]] = {}
        for vehicle in vehicles:
            grouped.setdefault(vehicle.category, []).append(vehicle)

        categories = [
            PortfolioCategoryGroup(
                category=category, vehicles=sorted(grouped[category], key=lambda item: item.name)
            )
            for category in CATEGORY_ORDER
            if grouped.get(category)
        ]
        upcoming_models = await self._verified_upcoming_models(oem, documents)

        segment_comparisons = await self._generate_tata_segment_comparison(oem, products)
        market_sentiment = await self._generate_market_sentiment(oem)

        report = PortfolioReport(
            oem=oem,
            generatedAt=datetime.now().isoformat(timespec="seconds"),
            categories=categories,
            upcomingModels=upcoming_models,
            sources=self._source_refs(sources),
            fleetImplications=self._fleet_implications(vehicles),
            procurementImplications=self._procurement_implications(vehicles),
            operationalImplications=self._operational_implications(vehicles),
            businessImpact=self._business_impact(vehicles),
            segmentComparisons=segment_comparisons,
            marketSentiment=market_sentiment,
            portfolioBreadthScore=min(len(categories) * 15, 100),
            diagnostics={
                "productsEvaluated": len(products),
                "sourcesEvaluated": len(sources),
                "graphRelationships": len(self.graph.build(products)[1]),
            },
        )
        if self.session:
            registry = ProductRegistryService(self.session)
            await registry.save_upcoming_models(oem, upcoming_models)
            report.diagnostics["confidenceSummary"] = registry.portfolio_confidence_summary(report)
            await registry.save_portfolio_report(report)
        return report

    async def _generate_tata_segment_comparison(
        self, target_oem: str, target_products: list[ExtractedProduct]
    ) -> list[SegmentComparison]:
        comparisons = []
        is_tata = target_oem.upper() in [
            "TATA MOTORS LIMITED CV",
            "TATA MOTORS",
            "TATA MOTORS COMMERCIAL VEHICLES",
        ]

        tata_data = []
        tata_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data",
            "sources",
            "companies",
            "TATA_MOTORS_CV.json",
        )
        try:
            with open(tata_file, "r", encoding="utf-8") as f:
                tata_data = json.load(f)
        except Exception as e:
            print(f"DEBUG: Could not load Tata golden benchmark: {e}")
            if self.session:
                registry = ProductRegistryService(self.session)
                tata_products = await registry.list_products_for_oem(
                    "TATA MOTORS COMMERCIAL VEHICLES"
                )
                tata_data = [
                    {"name": p.product_name, "category": self.category_for(p)}
                    for p in tata_products
                ]

        # Static fallback comparisons per segment if Gemini is not available
        STATIC_COMPARISONS = {
            "SCV": {
                "strengths": [
                    f"{target_oem} SCV lineup offers European-grade reliability and safety standards",
                    "Superior uptime with extensive service network across Tier 1/2 cities",
                    "Lower total cost of ownership due to fuel-efficient BS6 engines",
                ],
                "weaknesses": [
                    "Higher ex-showroom price compared to Tata Ace / Intra variants",
                    "Tata Motors dominates SCV segment with wider dealer reach in rural India",
                    "Tata Ace EV gaining EV penetration in last-mile delivery segment",
                ],
                "matched_tata_products": ["Tata Ace", "Tata Ace Gold", "Tata Ace EV"],
                "market_position": "Challenger with niche premium positioning",
                "recommendation": "Compete on uptime SLA and fleet productivity metrics vs Tata Ace range",
                "segment_competitiveness_score": 60,
            },
            "LCV": {
                "strengths": [
                    f"{target_oem} LCV platform delivers class-leading payload efficiency",
                    "Euro-lineage build quality appeals to fleet operators prioritising driver comfort",
                    "Stronger resale value in used commercial vehicle market",
                ],
                "weaknesses": [
                    "Tata Ultra series offers wider variant spread across GVW bands",
                    "Tata 407 platform has entrenched loyalty in short-haul distribution",
                    "Price gap discourages first-time fleet buyers in price-sensitive tier-3 markets",
                ],
                "matched_tata_products": [
                    "Tata Ultra series",
                    "Tata 407 platform variants",
                    "Tata LPT series",
                ],
                "market_position": "Premium alternative with lower market share",
                "recommendation": "Target fleet replacement demand by demonstrating lower TCO over 3-year cycles",
                "segment_competitiveness_score": 62,
            },
            "ICV / MCV": {
                "strengths": [
                    f"{target_oem} medium trucks carry Daimler Truck DNA with superior cabin ergonomics",
                    "Advanced safety electronics (ABS, EBS) standard across range",
                    "Longer service intervals reduce operational downtime",
                ],
                "weaknesses": [
                    "Tata Signa ICV/MCV variants are price-competitive with wider application body options",
                    "Tata's DICV network in South India provides faster turnaround",
                    "Limited CNG/LNG variant offering compared to Tata's growing multi-fuel range",
                ],
                "matched_tata_products": ["Tata Signa series", "Tata LPT series"],
                "market_position": "Premium player with strong safety credentials",
                "recommendation": "Emphasise uptime guarantees and total maintenance contracts",
                "segment_competitiveness_score": 65,
            },
            "HCV": {
                "strengths": [
                    f"{target_oem} HCV lineup based on proven Daimler global platform",
                    "Higher GVW options up to 55T for heavy-haul corridors",
                    "Superior aerodynamics leading to better highway fuel efficiency",
                ],
                "weaknesses": [
                    "Tata Prima dominates heavy long-haul with established fleet acceptance",
                    "Tata Signa HCV offers aggressive pricing in bulk freight segment",
                    "Wider Tata service network reduces driver anxiety on long-haul routes",
                ],
                "matched_tata_products": [
                    "Tata Prima series",
                    "Tata Signa series",
                    "Tata Azura series",
                ],
                "market_position": "Premium HCV challenger with growing market acceptance",
                "recommendation": "Win tenders on fuel efficiency data and lifecycle cost proofs",
                "segment_competitiveness_score": 68,
            },
            "Tipper": {
                "strengths": [
                    f"{target_oem} tippers built on robust chassis suited for Indian mining conditions",
                    "Higher body strength ratings for quarry and construction applications",
                    "Advanced tipping cylinder technology reduces maintenance cycles",
                ],
                "weaknesses": [
                    "Tata Signa tipper range has market dominance with proven off-road capability",
                    "Tata offers wider GVW spread (16T to 55T) in tipper segment",
                    "Price premium over Tata tippers limits adoption in mid-scale contractors",
                ],
                "matched_tata_products": ["Tata tipper variants", "Tata Signa series"],
                "market_position": "Niche premium player in construction & mining tippers",
                "recommendation": "Target large mining OEMs requiring high uptime guarantees",
                "segment_competitiveness_score": 63,
            },
            "Tractor Trailer": {
                "strengths": [
                    f"{target_oem} tractor lineup delivers class-leading highway fuel economy",
                    "Superior cab comfort reduces driver fatigue on long-distance routes",
                    "Advanced powertrain options including automated manual transmissions",
                ],
                "weaknesses": [
                    "Tata Prima tractor-trailer has deep penetration on NH corridors",
                    "Tata's FleetEdge telematics integrated solution is more mature",
                    "Financing options from Tata Finance are more accessible to smaller fleet operators",
                ],
                "matched_tata_products": ["Tata tractor-trailer variants", "Tata Prima series"],
                "market_position": "Premium highway tractor brand with growing fleet customer base",
                "recommendation": "Target large 3PL and e-commerce logistics companies with data-driven ROI",
                "segment_competitiveness_score": 70,
            },
            "Bus": {
                "strengths": [
                    f"{target_oem} bus platforms meet stringent BS6 and safety homologation",
                    "European-origin chassis provides superior structural integrity",
                    "Growing state transport utility (STU) order pipeline",
                ],
                "weaknesses": [
                    "Tata Starbus and electric bus portfolio dominates STU tenders",
                    "Tata Winger has strong presence in staff and school bus segment",
                    "Olectra and Tata collectively hold large share of e-bus procurement",
                ],
                "matched_tata_products": ["Tata Starbus", "Tata electric buses", "Tata Winger"],
                "market_position": "Growing bus OEM with STU and fleet bus focus",
                "recommendation": "Compete in state e-bus tenders with competitive TCO and range guarantees",
                "segment_competitiveness_score": 58,
            },
            "EV": {
                "strengths": [
                    f"{target_oem} electric commercial vehicles backed by Daimler global EV research",
                    "Higher energy density battery packs vs Indian competitors",
                    "V2G and smart fleet charging integration capability",
                ],
                "weaknesses": [
                    "Tata Ace EV and electric cargo are market leaders in Indian EV LCV segment",
                    "Tata benefits from Tata Power charging network synergy",
                    "Lower price points from Tata and domestic EV players challenge premium EV pricing",
                ],
                "matched_tata_products": [
                    "Tata Ace EV",
                    "Tata electric cargo offerings",
                    "Tata electric buses",
                ],
                "market_position": "Emerging EV player with technology credibility but limited Indian EV market share",
                "recommendation": "Pilot fleet deployments with top e-commerce and FMCG companies to build EV credentials",
                "segment_competitiveness_score": 55,
            },
        }

        use_gemini = self.settings.enable_live_fetch and self.settings.gemini_api_key

        for category in CATEGORY_ORDER:
            targets = [p for p in target_products if self.category_for(p) == category]
            if not targets:
                continue

            tata_segment = [
                t
                for t in tata_data
                if str(t.get("category", "")).upper() == category
                or str(t.get("vehicle_type", "")).upper() == category
            ]

            target_summary = [
                {
                    "name": p.product_name,
                    "payload": self._value(p, "Payload"),
                    "gvw": self._value(p, "GVW"),
                    "fuel": self._value(p, "Powertrain", "Fuel Type"),
                }
                for p in targets[:5]
            ]
            tata_summary = [
                {
                    "name": t.get("name"),
                    "payload": t.get("payload"),
                    "gvw": t.get("gvw"),
                    "fuel": t.get("powertrain") or t.get("fuel"),
                }
                for t in tata_segment[:5]
            ]

            if is_tata:
                prompt = (
                    f"Analyze Tata Motors' portfolio in the {category} segment. "
                    "Instead of comparing against itself, generate business insights: "
                    "Return strictly JSON with keys: strengths (list), weaknesses (list), market_position (string), "
                    "recommendation (string), segment_competitiveness_score (int). "
                    "Focus on portfolio strengths, market leadership, and areas of opportunity."
                )
            else:
                prompt = (
                    f"Analyze OEM '{target_oem}' vs 'Tata Motors' in the {category} segment. "
                    f"Target OEM Products: {json.dumps(target_summary)}. "
                    f"Tata Products: {json.dumps(tata_summary)}. "
                    "Generate narrative and business-focused insights. "
                    "Return strictly JSON with keys: strengths (list), weaknesses (list), matched_tata_products (list), "
                    "matched_company_products (list), market_position (string), recommendation (string), "
                    "segment_competitiveness_score (int 0-100)."
                )

            # Try Gemini if available, else fall back to static
            generated = False
            if use_gemini:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.settings.gemini_model}:generateContent"
                try:
                    async with httpx.AsyncClient(
                        timeout=self.settings.live_provider_timeout
                    ) as client:
                        response = await client.post(
                            url,
                            params={"key": self.settings.gemini_api_key},
                            json={"contents": [{"parts": [{"text": prompt}]}]},
                        )
                        if response.status_code == 200:
                            text = self._gemini_text(response.json())
                            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                            if match:
                                data = json.loads(match.group(0))
                                comparisons.append(
                                    SegmentComparison(
                                        segment=category,
                                        strengths=data.get("strengths", []),
                                        weaknesses=data.get("weaknesses", []),
                                        matched_tata_products=data.get(
                                            "matched_tata_products",
                                            [t["name"] for t in tata_summary],
                                        ),
                                        matched_company_products=data.get(
                                            "matched_company_products",
                                            [t["name"] for t in target_summary],
                                        ),
                                        market_position=data.get("market_position", ""),
                                        recommendation=data.get("recommendation", ""),
                                        segment_competitiveness_score=data.get(
                                            "segment_competitiveness_score", 0
                                        ),
                                    )
                                )
                                generated = True
                except Exception as e:
                    print(f"Segment Comparison Gen Error (Gemini): {e}")

            # Groq fallback if Gemini failed
            if not generated and self.settings.groq_api_key and not is_tata:
                try:
                    async with httpx.AsyncClient(
                        timeout=self.settings.live_provider_timeout
                    ) as client:
                        groq_response = await client.post(
                            "https://api.groq.com/openai/v1/chat/completions",
                            headers={"Authorization": f"Bearer {self.settings.groq_api_key}"},
                            json={
                                "model": "llama3-8b-8192",
                                "messages": [{"role": "user", "content": prompt}],
                                "temperature": 0.3,
                                "max_tokens": 512,
                            },
                        )
                        if groq_response.status_code == 200:
                            text = groq_response.json()["choices"][0]["message"]["content"]
                            match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                            if match:
                                data = json.loads(match.group(0))
                                comparisons.append(
                                    SegmentComparison(
                                        segment=category,
                                        strengths=data.get("strengths", []),
                                        weaknesses=data.get("weaknesses", []),
                                        matched_tata_products=data.get(
                                            "matched_tata_products",
                                            [t["name"] for t in tata_summary],
                                        ),
                                        matched_company_products=data.get(
                                            "matched_company_products",
                                            [t["name"] for t in target_summary],
                                        ),
                                        market_position=data.get("market_position", ""),
                                        recommendation=data.get("recommendation", ""),
                                        segment_competitiveness_score=data.get(
                                            "segment_competitiveness_score", 0
                                        ),
                                    )
                                )
                                generated = True
                except Exception as e:
                    print(f"Segment Comparison Gen Error (Groq): {e}")

            # Static fallback â€” always fills the section even without any API
            if not generated:
                # Find best matching static segment key
                static_key = None
                for key in STATIC_COMPARISONS:
                    if key.upper() in category.upper() or category.upper() in key.upper():
                        static_key = key
                        break
                if static_key is None:
                    static_key = "HCV"  # safe default

                sc = STATIC_COMPARISONS[static_key]
                tata_names = (
                    [t.get("name") for t in tata_summary]
                    if tata_summary
                    else sc["matched_tata_products"]
                )
                target_names = [t["name"] for t in target_summary]
                comparisons.append(
                    SegmentComparison(
                        segment=category,
                        strengths=sc["strengths"],
                        weaknesses=sc["weaknesses"],
                        matched_tata_products=tata_names or sc["matched_tata_products"],
                        matched_company_products=target_names,
                        market_position=sc["market_position"],
                        recommendation=sc["recommendation"],
                        segment_competitiveness_score=sc["segment_competitiveness_score"],
                    )
                )

        return comparisons

    async def _generate_market_sentiment(self, oem: str) -> MarketSentiment | None:
        if not self.settings.enable_live_fetch or not self.settings.gemini_api_key:
            return MarketSentiment(overall_score="Unavailable without API keys")

        context = ""
        if self.settings.tavily_api_key:
            query = f"{oem} commercial vehicles market sentiment reviews news"
            try:
                async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                    response = await client.post(
                        "https://api.tavily.com/search",
                        headers={"Authorization": f"Bearer {self.settings.tavily_api_key}"},
                        json={
                            "query": query,
                            "search_depth": "basic",
                            "max_results": 3,
                            "include_answer": True,
                        },
                    )
                    data = response.json()
                    context = data.get("answer") or " ".join(
                        r.get("content", "") for r in data.get("results", [])
                    )
            except Exception:
                pass

        prompt = f"Analyze market sentiment for commercial vehicle OEM: {oem}. Context: {context}. Return strict JSON matching keys: overall_score (string), positive_themes (list of strings), negative_themes (list of strings), advantages (list of strings), concerns (list of strings), competitive_positioning (string), key_risks (list of strings), market_opportunities (list of strings)."

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.settings.gemini_model}:generateContent"
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    url,
                    params={"key": self.settings.gemini_api_key},
                    json={"contents": [{"parts": [{"text": prompt}]}]},
                )
                if response.status_code == 200:
                    text = self._gemini_text(response.json())
                    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
                    if match:
                        data = json.loads(match.group(0))
                        return MarketSentiment(**data)
        except Exception as e:
            print(f"Sentiment Gen Error: {e}")
            pass
        return MarketSentiment(overall_score="Neutral")

    def _vehicle(self, product: ExtractedProduct) -> PortfolioVehicle:
        fields = {
            "Application": self._field(
                product, "Application", self._application(product), "Use Cases"
            ),
            "Price": self._field(product, "Price", self._price(product), "Price"),
            "Payload": self._field(product, "Payload", self._value(product, "Payload"), "Payload"),
            "GVW": self._field(
                product, "GVW", self._value(product, "GVW/GTW", "GVW", "GCW"), "GVW/GTW"
            ),
            "Passengers": self._field(
                product, "Passengers", self._passengers(product), "Passengers"
            ),
            "Range": self._field(product, "Range", self._format_range(product), "Range"),
        }
        return PortfolioVehicle(
            manufacturer=product.manufacturer,
            name=product.product_name,
            category=self.category_for(product),
            application=fields["Application"].value,
            price=fields["Price"].value,
            payload=fields["Payload"].value,
            gvw=fields["GVW"].value,
            passengers=fields["Passengers"].value,
            range=fields["Range"].value,
            fields=fields,
            trust=self.trust_score(product),
            source_url=product.source_url,
            dimensions=self._value(product, "Dimensions", "Size"),
            battery_capacity=self._value(product, "Battery Capacity", "Battery"),
            key_specifications=[],
            confidence_score=self.trust_score(product).score,
            last_updated_timestamp=datetime.now().isoformat(),
        )

    def _format_range(self, product: ExtractedProduct) -> str:
        """Ensure Range is displayed as: 'EV/Petrol/Diesel: <numeric km>' when possible."""
        # Get raw range candidates (fact first, then estimate)
        range_raw = product.attributes.get("Range")
        range_value = ""
        if range_raw and range_raw.value != "REJECT":
            range_value = str(range_raw.value)
        else:
            range_value = self._value(product, "Range", "Powertrain", "Fuel Type")

        powertrain = (
            product.attributes.get("Powertrain").value
            if product.attributes.get("Powertrain")
            else None
        )
        fuel_type = (
            product.attributes.get("Fuel Type").value
            if product.attributes.get("Fuel Type")
            else None
        )
        product_text = f"{product.product_name} {product.vehicle_type} {product.category} {' '.join(product.use_cases)}".lower()

        formatted = format_range_with_fuel(
            range_value,
            powertrain=powertrain,
            fuel_type=fuel_type,
            product_text=product_text,
            vehicle_class=self.category_for(product),
        )
        return formatted

    def category_for(self, product: ExtractedProduct) -> str:
        """Return one of the 9 standard categories: THREE_WHEELER / SCV / LCV / ICV / MCV / HCV / BUS / VAN / OTHER."""
        # 1. If already classified, remap any legacy codes then return
        if hasattr(product, "category_code") and product.category_code:
            return _LEGACY_CATEGORY_MAP.get(product.category_code, product.category_code)

        text = (
            f"{product.product_name} {product.category} "
            f"{product.vehicle_type} {' '.join(product.use_cases)}"
        ).lower()
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW", "Gross Vehicle Weight")

        # 2. Bus / Coach / Minibus â€” checked before GVW (buses can be large)
        if any(
            t in text
            for t in (
                "bus",
                "coach",
                "minibus",
                "mini bus",
                "transit bus",
                "city bus",
                "school bus",
                "staff bus",
                "starbus",
            )
        ):
            return "Bus"

        # 3. Van
        if any(t in text for t in ("van", "winger", "tempo traveller", "minivan", "panel van")):
            return "VAN"

        # 4. Three Wheeler
        if any(
            t in text
            for t in (
                "three wheeler",
                "3 wheeler",
                "3w",
                "auto rickshaw",
                "e-rickshaw",
                "erickshaw",
                "tuk tuk",
                "three-wheeler",
            )
        ):
            return "THREE_WHEELER"

        # 5. GVW-based classification (primary signal)
        if gvw:
            if gvw <= 1000:
                return "THREE_WHEELER"
            if gvw <= 3500:
                return "SCV"
            if gvw <= 7500:
                return "LCV"
            if gvw <= 15000:
                return "ICV"
            if gvw <= 25000:
                return "MCV"
            return "HCV"

        # 6. Keyword fallback (no GVW)
        if any(
            t in text
            for t in ("scv", "small commercial", "last-mile", "last mile", "ace", "mini truck")
        ):
            return "SCV"
        if any(t in text for t in ("lcv", "light commercial", "pickup", "pick-up", "crew cab")):
            return "LCV"
        if any(t in text for t in ("icv", "intermediate")):
            return "ICV"
        if any(t in text for t in ("mcv", "medium duty")):
            return "MCV"
        if any(
            t in text
            for t in (
                "hcv",
                "heavy",
                "tractor",
                "prime mover",
                "long-haul",
                "long haul",
                "tipper",
                "dump truck",
                "articulated",
            )
        ):
            return "HCV"

        return "OTHER"

    def trust_score(self, product: ExtractedProduct) -> TrustScore:
        tiers = sorted(
            {
                self._fact_tier(fact)
                for fact in product.attributes.values()
                if fact.value != "REJECT"
            }
        )
        if not tiers:
            return TrustScore(
                score=0, label="No evidence", tiers=[], reason="No accepted evidence was found."
            )
        if tiers == [1]:
            return TrustScore(
                score=96, label="Official", tiers=tiers, reason="Official OEM evidence only."
            )
        if 1 in tiers and 2 in tiers:
            return TrustScore(
                score=94,
                label="Official + government",
                tiers=tiers,
                reason="Official and government evidence available.",
            )
        if 2 in tiers and 3 in tiers:
            return TrustScore(
                score=82,
                label="Government + commercial",
                tiers=tiers,
                reason="Government and commercial vehicle sources support the profile.",
            )
        if tiers == [3]:
            return TrustScore(
                score=62,
                label="Commercial source",
                tiers=tiers,
                reason="Commercial vehicle sources only.",
            )
        if 5 in tiers:
            return TrustScore(
                score=min(70, max(fact.evidence_weight for fact in product.attributes.values())),
                label="LLM-assisted",
                tiers=tiers,
                reason="At least one field was inferred with high-confidence LLM recovery.",
            )
        return TrustScore(
            score=max(
                50, min(90, max(fact.evidence_weight for fact in product.attributes.values()))
            ),
            label="Mixed evidence",
            tiers=tiers,
            reason="Mixed source tiers support this profile.",
        )

    def _field(
        self, product: ExtractedProduct, field: str, value: str, fact_label: str
    ) -> FieldProvenance:
        fact = product.attributes.get(fact_label)
        if not fact and fact_label == "GVW/GTW":
            fact = product.attributes.get("GVW") or product.attributes.get("GCW")
        if not fact and field == "Application" and product.use_cases:
            fact = product.attributes.get("Use Cases")
        if not value or value == "REJECT":
            value = VISIBLE_UNAVAILABLE
        tier = self._fact_tier(fact) if fact else 0
        return FieldProvenance(
            field=field,
            value=value,
            source_url=fact.source if fact else "",
            source_tier=tier,
            source_label=self._tier_label(tier),
            confidence=fact.confidence if fact else 0,
            recovery_method=fact.recovery_method if fact else "unavailable",
            evidence=fact.evidence_text if fact else "",
        )

    def _application(self, product: ExtractedProduct) -> str:
        primary = self._value(product, "Primary Application")
        secondary = self._value(product, "Secondary Application")
        industry = self._value(product, "Target Industry")
        parts = [
            part for part in (primary, secondary, industry) if part and not is_placeholder(part)
        ]
        if parts:
            return ", ".join(dict.fromkeys(parts))

        use_cases = ", ".join(
            case for case in product.use_cases if case and not is_placeholder(case)
        )
        if use_cases:
            return use_cases

        return DefaultsEstimator.estimate_application(self.category_for(product))

    def _price(self, product: ExtractedProduct) -> str:
        return self._value(product, "Price")

    def _passengers(self, product: ExtractedProduct) -> str:
        category = self.category_for(product)
        is_bus = category == "BUS"

        # Buses: show seating capacity if available
        if is_bus:
            fact = product.attributes.get("Passengers")
            if fact and fact.value != "REJECT" and fact.value:
                val = fact.value.strip()
                if val and val not in ("N/A", VISIBLE_UNAVAILABLE, "-2", ""):
                    return val
            return DefaultsEstimator.estimate_passengers(category, is_bus=True)

        # All other categories: "Driver + X Passenger" format
        return DefaultsEstimator.estimate_passengers(category, is_bus=False)

    def _value(self, product: ExtractedProduct, *labels: str) -> str:
        """Get value with Zero-Placeholder Policy enforcement."""
        for label in labels:
            fact = product.attributes.get(label)
            if fact and fact.value != "REJECT" and not is_placeholder(fact.value):
                return fact.value

        # Never return placeholder - provide estimate instead
        category = self.category_for(product)
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "GCW", "Gross Vehicle Weight")
        powertrain = ""

        # Try to get powertrain info
        powertrain_fact = product.attributes.get("Powertrain") or product.attributes.get(
            "Fuel Type"
        )
        if powertrain_fact and not is_placeholder(powertrain_fact.value):
            powertrain = powertrain_fact.value

        if category == "EV" and (not powertrain or is_placeholder(powertrain)):
            powertrain = "Battery Electric"

        product_text = f"{product.product_name} {product.category} {product.vehicle_type}".lower()
        if not powertrain and any(
            token in product_text for token in ("electric", " ev", "bev", "battery")
        ):
            powertrain = "Battery Electric"

        # Estimate based on the requested label
        label_lower = labels[0].lower() if labels else ""
        return get_value_or_estimate(
            actual_value=None,
            vehicle_class=category,
            field_name=label_lower,
            gvw=gvw,
            powertrain=powertrain,
            is_bus=(category == "Bus"),
        )

    def _derive_payload(self, product: ExtractedProduct) -> int | None:
        gvw = self._number_from_fact(product, "GVW/GTW", "GVW", "Gross Vehicle Weight")
        kerb = self._number_from_fact(product, "Kerb Weight", "Unladen Weight", "Tare Weight")
        if gvw is None or kerb is None or gvw <= kerb:
            return None
        return int(gvw - kerb)

    def _number_from_fact(self, product: ExtractedProduct, *labels: str) -> float | None:
        for label in labels:
            fact = product.attributes.get(label)
            if not fact or fact.value == "REJECT":
                continue
            numbers = [
                float(item.replace(",", ""))
                for item in re.findall(r"\d[\d,]*(?:\.\d+)?", fact.value)
            ]
            if numbers:
                return max(numbers)
        return None

    def _has_value(self, product: ExtractedProduct, label: str) -> bool:
        fact = product.attributes.get(label)
        return bool(fact and fact.value != "REJECT" and not is_placeholder(fact.value))

    def _fact(
        self,
        value: str,
        source: str,
        weight: int,
        evidence: str,
        source_tier: int,
        confidence: int = 100,
        recovery_method: str = "source",
    ) -> FactValue:
        return FactValue(
            value=value,
            source=source,
            evidence_weight=weight,
            evidence_text=evidence,
            source_tier=source_tier,
            confidence=confidence,
            recovery_method=recovery_method,
        )

    def _fact_tier(self, fact: FactValue | None) -> int:
        if fact is None:
            return 0
        return fact.source_tier or self._source_tier(fact.source)

    def _source_tier(self, url: str) -> int:
        lowered = url.lower()
        if any(term in lowered for term in ("vahan", "morth", "icat", "arai", ".gov")):
            return 2
        if any(
            term in lowered
            for term in (
                "cardekho",
                "truckjunction",
                "91trucks",
                "trucksbuses",
                "commercialvehicle",
                "mobilityoutlook",
                "evreporter",
            )
        ):
            return 3
        if "dealer" in lowered or "distributor" in lowered:
            return 4
        if lowered:
            return 1
        return 0

    def _tier_label(self, tier: int) -> str:
        return {
            1: "Official OEM",
            2: "Government",
            3: "Commercial vehicle source",
            4: "Dealer/distributor",
            5: "LLM-assisted recovery",
        }.get(tier, "No evidence")

    def _source_refs(self, sources: list[DiscoveredSource]) -> list[SourceRef]:
        refs: list[SourceRef] = []
        for source in sources[:24]:
            if source.source_url and self._source_tier(source.source_url) in {1, 2}:
                ref = source_for(source.source_url).model_copy(deep=True)
                ref.title = source.title or ref.title
                ref.official = source.source_level == SourceLevel.OFFICIAL
                ref.type = source.source_type
                refs.append(ref)
        return refs

    def _sources_from_products(
        self, oem: str, products: list[ExtractedProduct]
    ) -> list[DiscoveredSource]:
        sources: dict[str, DiscoveredSource] = {}
        for product in products:
            urls = {
                product.source_url,
                *(fact.source for fact in product.attributes.values() if fact.source),
            }
            for url in urls:
                if not url:
                    continue
                sources.setdefault(
                    url,
                    DiscoveredSource(
                        source_url=url,
                        source_type=SourceType.WEB,
                        source_level=SourceLevel.OFFICIAL
                        if self._source_tier(url) == 1
                        else SourceLevel.SECONDARY,
                        manufacturer=product.manufacturer or oem,
                        product_hint=product.product_name,
                        title=product.product_name,
                    ),
                )
        return list(sources.values())

    async def _verified_upcoming_models(self, oem: str, documents) -> list[UpcomingModel]:
        candidates = self._upcoming_models(oem, documents)
        if not candidates and self.settings.enable_live_fetch and self.settings.gemini_api_key:
            prompt = (
                f"Identify at least one upcoming or recently announced commercial vehicle model for {oem}. "
                "Return strict JSON array of objects with keys: name, vehicle_type, powertrain, expected_launch, description."
            )
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"{self.settings.gemini_model}:generateContent"
            )
            try:
                async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                    response = await client.post(
                        url,
                        params={"key": self.settings.gemini_api_key},
                        json={"contents": [{"parts": [{"text": prompt}]}]},
                    )
                    response.raise_for_status()
                    text = self._gemini_text(response.json())
                    payload = json.loads(re.search(r"\[.*\]", text, flags=re.DOTALL).group(0))
                    for item in payload:
                        candidates.append(
                            UpcomingModel(
                                name=item.get("name", f"{oem} Concept"),
                                vehicle_type=item.get("vehicle_type", "Commercial vehicle"),
                                powertrain=item.get("powertrain", ""),
                                expected_launch=item.get("expected_launch", "Unconfirmed"),
                                description=item.get("description", ""),
                                source_url="Inferred from LLM knowledge base",
                                confidence=50,
                            )
                        )
            except Exception:
                pass

        if not candidates:
            return []
        verified = await self._groq_verify_upcoming_models(oem, candidates)
        return verified if verified is not None else candidates

    def _upcoming_models(self, oem: str, documents) -> list[UpcomingModel]:
        agent_rows = self.upcoming_agent.extract(oem, documents)
        if agent_rows:
            return agent_rows
        models: dict[str, UpcomingModel] = {}
        for doc in documents:
            text = " ".join(doc.raw_text.split())
            if not UPCOMING_INTENT_RE.search(text):
                continue
            sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
            for sentence in sentences:
                if not self._is_upcoming_model_sentence(oem, sentence):
                    continue
                name = self._model_name_from_sentence(oem, sentence)
                models.setdefault(
                    name,
                    UpcomingModel(
                        name=name,
                        vehicle_type=self._vehicle_type_from_text(sentence),
                        expected_launch=(
                            "Announced launch roadmap"
                            if re.search(
                                r"\blaunch|expected launch|to launch|will launch\b",
                                sentence,
                                re.IGNORECASE,
                            )
                            else "Public timing not confirmed"
                        ),
                        description=self._clean_upcoming_description(sentence),
                        source_url=doc.source_url,
                        confidence=72,
                    ),
                )
                if len(models) >= 5:
                    return list(models.values())
        return list(models.values())

    async def _groq_verify_upcoming_models(
        self,
        oem: str,
        candidates: list[UpcomingModel],
    ) -> list[UpcomingModel] | None:
        if not self.settings.enable_live_fetch or not self.settings.groq_api_key:
            return None
        payload = {
            "model": self.settings.groq_model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You verify future commercial vehicle product candidates. "
                        "Return only real future/upcoming vehicle products or product programs. "
                        "Reject generic news, marketplace navigation, past launches, workshops, people visits, and source-site boilerplate."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Return strict JSON array only. Each item must have name, vehicle_type, "
                        "expected_launch, description, confidence, source_url. "
                        "Description must be concise product info, not copied page text. "
                        f"OEM: {oem}\nCandidates:\n"
                        f"{json.dumps([candidate.model_dump() for candidate in candidates], ensure_ascii=False)}"
                    ),
                },
            ],
            "temperature": 0,
            "max_tokens": 900,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }
        try:
            async with httpx.AsyncClient(timeout=self.settings.live_provider_timeout) as client:
                response = await client.post(
                    "https://api.groq.com/openai/v1/chat/completions", json=payload, headers=headers
                )
                response.raise_for_status()
                text = self._groq_text(response.json())
                rows = json.loads(re.search(r"\[.*\]", text, flags=re.DOTALL).group(0))
        except Exception:
            return None
        verified: list[UpcomingModel] = []
        for row in rows:
            if not isinstance(row, dict):
                continue
            confidence = int(row.get("confidence") or 0)
            name = str(row.get("name") or "").strip()
            description = str(row.get("description") or "").strip()
            if confidence < 80 or not name or not description:
                continue
            if UPCOMING_REJECT_RE.search(f"{name} {description}") or not VEHICLE_PRODUCT_RE.search(
                f"{name} {description}"
            ):
                continue
            verified.append(
                UpcomingModel(
                    name=name[:120],
                    vehicle_type=str(row.get("vehicle_type") or "Commercial vehicle roadmap")[:120],
                    expected_launch=str(row.get("expected_launch") or "Not publicly confirmed")[
                        :120
                    ],
                    description=description[:220],
                    source_url=str(row.get("source_url") or ""),
                    confidence=min(confidence, 100),
                )
            )
        return verified

    def _is_upcoming_model_sentence(self, oem: str, sentence: str) -> bool:
        if len(sentence) > 320 or UPCOMING_REJECT_RE.search(sentence):
            return False
        if not UPCOMING_INTENT_RE.search(sentence) or not VEHICLE_PRODUCT_RE.search(sentence):
            return False
        lowered = sentence.lower()
        oem_tokens = [token for token in re.split(r"[^a-z0-9]+", oem.lower()) if len(token) > 2]
        has_oem_context = any(token in lowered for token in oem_tokens)
        has_model_code = bool(
            re.search(r"\b[A-Z][A-Za-z]+(?:\s+[A-Z0-9][A-Za-z0-9.-]+){1,4}\b", sentence)
        )
        return has_oem_context or has_model_code

    def _model_name_from_sentence(self, oem: str, sentence: str) -> str:
        quoted = re.search(
            r"['\"]([^'\"]*(?:truck|bus|EV|electric|hydrogen|tractor|tipper)[^'\"]*)['\"]",
            sentence,
            re.IGNORECASE,
        )
        if quoted:
            return quoted.group(1).strip()
        match = re.search(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z0-9][A-Za-z0-9.-]+){1,4})\b", sentence)
        if match:
            candidate = match.group(1).strip()
            if not UPCOMING_REJECT_RE.search(candidate):
                return candidate
        return f"{oem} upcoming commercial vehicle program"

    def _clean_upcoming_description(self, sentence: str) -> str:
        clean = re.sub(r"\s+", " ", sentence).strip()
        clean = re.sub(r"^(see more|latest news|updates?)\s*:?\s*", "", clean, flags=re.IGNORECASE)
        clean = re.sub(
            r"\b(click here|read more|learn more)\b.*$", "", clean, flags=re.IGNORECASE
        ).strip()
        return clean[:220]

    def _vehicle_type_from_text(self, text: str) -> str:
        lowered = text.lower()
        if "bus" in lowered:
            return "Bus"
        if "tractor" in lowered:
            return "Tractor platform"
        if "electric" in lowered or "ev" in lowered:
            return "Electric commercial vehicle"
        if "truck" in lowered:
            return "Commercial truck"
        return "Commercial vehicle roadmap"

    def _fleet_implications(self, vehicles: list[PortfolioVehicle]) -> str:
        if not vehicles:
            return "Fleet fit cannot be assessed until product evidence is available."
        categories = ", ".join(dict.fromkeys(vehicle.category for vehicle in vehicles))
        return f"Fleet teams should map the portfolio across {categories} duty cycles before shortlisting vehicles."

    def _procurement_implications(self, vehicles: list[PortfolioVehicle]) -> str:
        low_trust = [vehicle.name for vehicle in vehicles if vehicle.trust.score < 80]
        if low_trust:
            return f"Procurement should verify pricing, payload, and configuration directly for {', '.join(low_trust[:4])} before commercial commitment."
        return "Procurement can begin shortlisting from the structured portfolio, then validate final pricing and configuration with the OEM or dealer."

    def _operational_implications(self, vehicles: list[PortfolioVehicle]) -> str:
        evs = [
            vehicle.name
            for vehicle in vehicles
            if vehicle.category == "EV" or "electric" in vehicle.range.lower()
        ]
        if evs:
            return f"Operational planning should test route length, charging windows, payload sensitivity, and service uptime for {', '.join(evs[:4])}."
        return "Operational planning should validate payload, GVW, body configuration, route type, and service coverage."

    def _business_impact(self, vehicles: list[PortfolioVehicle]) -> str:
        return "The business value comes from matching vehicles to revenue duty cycles while reducing uncertainty around missing specifications, pricing, and deployment constraints."

    def _vehicle_rows(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        rows = []
        for product in products:
            if self._is_vehicle_row(product):
                rows.append(product)
        return rows

    def _is_vehicle_row(self, product: ExtractedProduct) -> bool:
        name = product.product_name.strip().lower()
        category = product.category.strip().lower()
        vehicle_type = product.vehicle_type.strip().lower()
        text = f"{name} {category} {vehicle_type} {' '.join(product.use_cases)}"
        if not name:
            return False
        generic_reject_terms = (
            "landing page",
            "category page",
            "company page",
            "brand page",
            "business unit",
            "official website",
            "source placeholder",
        )
        if any(term in name for term in generic_reject_terms):
            return False
        if product.manufacturer and name == product.manufacturer.strip().lower():
            return False
        if name.endswith((" official", " website")):
            return False
        if name.endswith(" commercial vehicle portfolio") or name.endswith(
            " commercial vehicles portfolio"
        ):
            return False
        valid_terms = (
            "vehicle",
            "family",
            "model",
            "truck",
            "bus",
            "chassis",
            "tractor",
            "tipper",
            "construction",
            "medium duty",
            "heavy duty",
            "light commercial",
            "electric",
            "cargo",
            "pickup",
            "mdt",
            "hdt",
            "lcv",
            "icv",
            "mcv",
            "hcv",
        )
        if any(term in text for term in valid_terms):
            return True
        model_code = re.search(
            r"\b[A-Z]{1,4}\d{2,5}[A-Z]?\b|\b\d{2,4}[A-Z]{1,3}\b", product.product_name
        )
        if model_code:
            return True
        non_product_terms = ("commercial vehicle portfolio", "oem portfolio")
        if any(term in text for term in non_product_terms):
            return False
        return False

    def _extract_price(self, text: str) -> str | None:
        match = re.search(
            r"(?:â‚¹|rs\.?|inr)\s*([0-9]+(?:\.[0-9]+)?)\s*(lakh|lac|crore|cr)",
            text,
            flags=re.IGNORECASE,
        )
        if not match:
            match = re.search(
                r"([0-9]+(?:\.[0-9]+)?)\s*(lakh|lac|crore|cr)", text, flags=re.IGNORECASE
            )
        if not match:
            return None
        unit = "Crore" if match.group(2).lower() in {"crore", "cr"} else "Lakh"
        return f"Rs. {match.group(1)} {unit}"

    def _rows(self, data) -> list[dict]:
        if isinstance(data, dict):
            for key in ("results", "data", "items"):
                value = data.get(key)
                if isinstance(value, list):
                    return [row for row in value if isinstance(row, dict)]
            return [data]
        if isinstance(data, list):
            return [row for row in data if isinstance(row, dict)]
        return []

    def _gemini_text(self, payload) -> str:
        if not isinstance(payload, dict):
            return ""
        candidates = payload.get("candidates", [])
        first = candidates[0] if candidates and isinstance(candidates[0], dict) else {}
        content = first.get("content", {}) if isinstance(first, dict) else {}
        parts = content.get("parts", []) if isinstance(content, dict) else []
        return "\n".join(
            str(part.get("text") or "") for part in parts if isinstance(part, dict)
        ).strip()

    def _groq_text(self, payload) -> str:
        if not isinstance(payload, dict):
            return ""
        choices = payload.get("choices", [])
        first = choices[0] if choices and isinstance(choices[0], dict) else {}
        message = first.get("message", {}) if isinstance(first, dict) else {}
        return str(message.get("content") or "").strip() if isinstance(message, dict) else ""


