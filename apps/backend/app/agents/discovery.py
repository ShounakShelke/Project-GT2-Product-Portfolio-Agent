from __future__ import annotations
import asyncio
import logging
from typing import Dict, Any, List

from app.schemas.enums import SourceLevel
from app.schemas.research import DiscoveredSource, ExtractedProduct, OemCoverage, QueryPlan
from app.services.catalog import PRODUCTS, SOURCE_TEXT, source_for
from app.services.oem_registry import configured_oem_names
from app.services.registry_evidence import registry_evidence_sources
# These will be implemented fully in Phase 4, stubbing for now
# from app.services.search_service import ParallelSearchService
# from app.knowledge.freshness_engine import FreshnessEngine
from app.knowledge.sync_service import KnowledgeSyncService

logger = logging.getLogger(__name__)


class SourceDiscoveryService:
    """Registry-backed source discovery adapter used by the research pipeline."""

    def discover(self, plan: QueryPlan) -> list[DiscoveredSource]:
        if "out_of_scope" in plan.filters:
            return []

        products = self._candidate_products(plan)
        urls: dict[str, DiscoveredSource] = {}
        for product in products:
            source = source_for(product["source_url"])
            urls[source.url] = DiscoveredSource(
                source_url=source.url,
                source_type=source.type,
                source_level=SourceLevel.OFFICIAL,
                manufacturer=product["manufacturer"],
                product_hint=product["product_name"],
                title=source.title,
                seed_text=SOURCE_TEXT.get(source.url),
            )

        if plan.manufacturers:
            for source in registry_evidence_sources(plan.manufacturers):
                urls.setdefault(source.source_url, source)

        return list(urls.values())

    def _candidate_products(self, plan: QueryPlan) -> list[dict]:
        query = plan.query.lower()
        products = PRODUCTS
        if plan.products:
            wanted = {product.lower() for product in plan.products}
            products = [p for p in products if p["product_name"].lower() in wanted]
        elif plan.manufacturers:
            wanted_makers = {maker.lower() for maker in plan.manufacturers}
            products = [p for p in products if p["manufacturer"].lower() in wanted_makers]
        elif "tata" in query and "volvo" in query:
            products = [
                p
                for p in PRODUCTS
                if p["manufacturer"].startswith("Tata") or p["manufacturer"] == "Volvo Trucks"
            ]
        elif "volvo" in query and "scania" in query:
            products = [
                p
                for p in PRODUCTS
                if p["product_name"]
                in {"Volvo FM Electric", "Scania 45R Electric", "Scania Battery Electric Truck"}
            ]

        if "electric" in plan.filters:
            products = [p for p in products if "electric" in p["powertrain"].lower()]
        return products

    def coverage(
        self,
        plan: QueryPlan,
        products: list[ExtractedProduct],
        sources: list[DiscoveredSource],
    ) -> list[OemCoverage]:
        requested = plan.requestedOems or plan.manufacturers
        if not requested:
            return []

        configured = {name.lower() for name in configured_oem_names()}
        sources_by_maker: dict[str, set[str]] = {}
        for source in sources:
            sources_by_maker.setdefault(source.manufacturer.lower(), set()).add(
                source.source_url
            )

        products_by_maker: dict[str, list[ExtractedProduct]] = {}
        for product in products:
            products_by_maker.setdefault(product.manufacturer.lower(), []).append(product)
            sources_by_maker.setdefault(product.manufacturer.lower(), set()).add(
                product.source_url
            )

        coverage: list[OemCoverage] = []
        for oem in dict.fromkeys(requested):
            key = oem.lower()
            maker_products = products_by_maker.get(key, [])
            is_configured = key in configured
            if maker_products:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=is_configured,
                        evidenceStatus="Verified evidence available",
                        productsEvaluated=[product.product_name for product in maker_products],
                        sourcesFound=len(sources_by_maker.get(key, set())),
                        procurementUse="Can be evaluated",
                        notes=(
                            "Verified seed evidence is available in the current DRAF "
                            "knowledge base."
                        ),
                    )
                )
            elif is_configured:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=True,
                        evidenceStatus=(
                            "Configured OEM, but no verified product evidence ingested yet."
                        ),
                        productsEvaluated=[],
                        sourcesFound=0,
                        procurementUse="Cannot fairly evaluate yet",
                        notes=(
                            "Run ingestion for official webpages, brochures, PDFs, or "
                            "catalog sources before procurement scoring."
                        ),
                    )
                )
            else:
                coverage.append(
                    OemCoverage(
                        oem=oem,
                        requested=True,
                        configured=False,
                        evidenceStatus="Not configured in DRAF OEM registry",
                        productsEvaluated=[],
                        sourcesFound=0,
                        procurementUse="Outside configured scope",
                        notes="Add this OEM to the registry before ingestion and retrieval.",
                    )
                )
        return coverage

    def validate_url(self, url: str) -> bool:
        rejected = ("forum", "blog", "review", "news")
        return not any(part in url.lower() for part in rejected)


class DiscoveryAgent:
    """
    Consolidated Discovery Agent.
    Replaces: crawler_agent.py, oem_discovery_agent.py, research_agent.py

    Responsibilities:
    - Multi-source evidence collection (Tavily, Google, Bing via SearchService)
    - Caching via Freshness Engine (30-day cache)
    - Summarization before feeding to LLM
    - Triggering Knowledge Sync on newly discovered entities
    """
    def __init__(
        self,
        # search_service: ParallelSearchService,
        # freshness_engine: FreshnessEngine,
        sync_service: KnowledgeSyncService = None
    ):
        # self.search = search_service
        # self.freshness = freshness_engine
        self.sync_service = sync_service or KnowledgeSyncService()

    async def run(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        logger.info(f"DiscoveryAgent started for query: {query}")

        # 1. Check Freshness Engine (cache)
        # cached_result = await self.freshness.check(query)
        # if cached_result:
        #     return {"status": "success", "source": "cache", "data": cached_result}

        # 2. Parallel Search (Tavily + Google + Bing)
        # search_results = await self.search.execute(query)
        search_results = [{"source": "mock_tavily", "content": "Mock data for " + query}]

        # 3. Summarization (Reduce Tokens)
        summarized_data = self._summarize(search_results)

        # 4. Trigger Knowledge Sync (Update Neo4j/JSON)
        await self.sync_service.ingest_knowledge(
            entity_type="DiscoveredEntity",
            data={"content": summarized_data},
            source="DiscoveryAgent",
            confidence=85.0
        )

        return {
            "status": "success",
            "source": "web",
            "data": summarized_data
        }

    def _summarize(self, results: List[Dict[str, Any]]) -> str:
        """
        Summarize search results to reduce token count before passing to LLM.
        """
        # Placeholder for LLM summarization
        summary = " ".join([r.get("content", "") for r in results])
        return f"[Summarized] {summary}"


import asyncio
from crawlee.crawlers import PlaywrightCrawler, PlaywrightCrawlingContext
from typing import List, Dict, Any


class CrawlerAgent:
    def __init__(self, max_requests_per_crawl: int = 50):
        self.max_requests_per_crawl = max_requests_per_crawl

    async def crawl_domain(self, start_url: str) -> List[Dict[str, Any]]:
        """
        Crawls a domain starting from start_url and extracts relevant information.
        """
        results = []

        crawler = PlaywrightCrawler(
            max_requests_per_crawl=self.max_requests_per_crawl,
        )

        @crawler.router.default_handler
        async def default_handler(context: PlaywrightCrawlingContext) -> None:
            context.log.info(f"Processing {context.request.url} ...")

            # Enqueue links on the same domain
            await context.enqueue_links()

            # Extract basic info
            title = await context.page.title()

            # Try to get readable text instead of full HTML to save space
            text_content = await context.page.evaluate("document.body.innerText")

            results.append(
                {
                    "url": context.request.url,
                    "title": title,
                    "text_content": text_content[:5000],  # Truncate for safety
                    "status_code": context.response.status if context.response else 200,
                }
            )

        await crawler.run([start_url])
        return results


if __name__ == "__main__":
    # Simple test run
    agent = CrawlerAgent(max_requests_per_crawl=2)
    asyncio.run(agent.crawl_domain("https://example.com"))


from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.services.oem_coverage import OemCoverageService
from app.services.oem_registry import OemProfile


DISCOVERY_TERMS = (
    "product",
    "vehicle",
    "truck",
    "electric",
    "brochure",
    "download",
    "catalog",
    "spec",
    "press",
    "media",
    "news",
)


@dataclass(frozen=True)
class DiscoveredUrl:
    oem: str
    url: str
    sourceType: str
    depth: int
    discoveredAt: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class OemDiscoveryAgent:
    """Discovers official OEM pages and PDFs within domain boundaries."""

    def __init__(self, timeout: float = 8.0) -> None:
        self.timeout = timeout
        self.coverage = OemCoverageService()

    def registry_discovery_plan(self) -> list[dict]:
        return self.coverage.discovery_plan()

    async def crawl(
        self, profile: OemProfile, max_depth: int = 2, max_pages: int = 40
    ) -> list[DiscoveredUrl]:
        seeds = self._seed_urls(profile)
        allowed_domains = {domain.lower().removeprefix("www.") for domain in profile.domains}
        queue = deque((seed, 0) for seed in seeds)
        seen: set[str] = set()
        discovered: list[DiscoveredUrl] = []

        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            while queue and len(seen) < max_pages:
                url, depth = queue.popleft()
                if (
                    url in seen
                    or depth > max_depth
                    or not self._inside_domains(url, allowed_domains)
                ):
                    continue
                seen.add(url)
                source_type = "PDF" if urlparse(url).path.lower().endswith(".pdf") else "Web"
                discovered.append(
                    DiscoveredUrl(oem=profile.name, url=url, sourceType=source_type, depth=depth)
                )
                if source_type == "PDF":
                    continue
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                except httpx.HTTPError:
                    continue
                for link in self._extract_links(url, response.text):
                    if (
                        link not in seen
                        and self._looks_relevant(link)
                        and self._inside_domains(link, allowed_domains)
                    ):
                        queue.append((link, depth + 1))
        return discovered

    def _seed_urls(self, profile: OemProfile) -> list[str]:
        urls: list[str] = []
        for domain in profile.domains:
            base = f"https://{domain.strip('/')}"
            urls.extend(
                [base, f"{base}/products", f"{base}/vehicles", f"{base}/downloads", f"{base}/media"]
            )
        return urls

    def _extract_links(self, base_url: str, html: str) -> list[str]:
        soup = BeautifulSoup(html, "html.parser")
        links: list[str] = []
        for tag in soup.find_all("a", href=True):
            href = str(tag["href"]).strip()
            if not href or href.startswith(("mailto:", "tel:", "javascript:")):
                continue
            links.append(urljoin(base_url, href).split("#")[0])
        return links

    def _inside_domains(self, url: str, allowed_domains: set[str]) -> bool:
        host = urlparse(url).hostname or ""
        host = host.lower().removeprefix("www.")
        return any(host == domain or host.endswith(f".{domain}") for domain in allowed_domains)

    def _looks_relevant(self, url: str) -> bool:
        lowered = url.lower()
        return lowered.endswith(".pdf") or any(term in lowered for term in DISCOVERY_TERMS)


from app.schemas.research import ExtractedProduct, FactValue, QueryPlan, RawDocument
from app.services.catalog import PRODUCTS


class ExtractionAgent:
    async def extract(
        self, plan: QueryPlan, documents: list[RawDocument]
    ) -> list[ExtractedProduct]:
        if "out_of_scope" in plan.filters:
            return []
        urls = {doc.source_url for doc in documents}
        query = plan.query.lower()
        products = []
        if plan.products:
            wanted = {name.lower() for name in plan.products}
            return [
                self._to_extracted(product)
                for product in PRODUCTS
                if product["product_name"].lower() in wanted
            ]
        for product in PRODUCTS:
            if product["source_url"] in urls or product["product_name"].lower() in query:
                products.append(self._to_extracted(product))
        if not products:
            products = [self._to_extracted(p) for p in PRODUCTS if self._matches_plan(p, plan)]
        products.extend(self._extract_from_documents(plan, documents))
        return self._dedupe_products(products)

    def _matches_plan(self, product: dict, plan: QueryPlan) -> bool:
        if plan.manufacturers and product["manufacturer"] not in plan.manufacturers:
            return False
        if "electric" in plan.filters and "electric" not in product["powertrain"].lower():
            return False
        return True

    def _to_extracted(self, product: dict) -> ExtractedProduct:
        return ExtractedProduct(
            manufacturer=product["manufacturer"],
            product_name=product["product_name"],
            category=product["category"],
            vehicle_type=product["vehicle_type"],
            attributes=product["attributes"],
            use_cases=product["use_cases"],
            features=product["features"],
            source_url=product["source_url"],
            extraction_evidence_weight=max(
                (f.evidence_weight for f in product["attributes"].values()), default=75
            ),
        )

    def _extract_from_documents(
        self, plan: QueryPlan, documents: list[RawDocument]
    ) -> list[ExtractedProduct]:
        extracted: list[ExtractedProduct] = []
        for doc in documents:
            maker = str(doc.metadata.get("manufacturer") or "")
            if plan.manufacturers and maker not in plan.manufacturers:
                continue
            text = " ".join(doc.raw_text.split())
            lowered = text.lower()
            for name, category, vehicle_type, terms, use_cases in self._family_patterns(maker):
                if any(term in lowered for term in terms):
                    extracted.append(
                        ExtractedProduct(
                            manufacturer=maker,
                            product_name=name,
                            category=category,
                            vehicle_type=vehicle_type,
                            attributes=self._attributes_from_text(
                                name, text, doc.source_url, use_cases
                            ),
                            use_cases=use_cases,
                            features=self._features_from_text(text),
                            source_url=doc.source_url,
                            extraction_evidence_weight=82,
                        )
                    )
        return self._dedupe_products(extracted)

    def _family_patterns(
        self, maker: str
    ) -> list[tuple[str, str, str, tuple[str, ...], list[str]]]:
        if maker == "ASHOK LEYLAND LIMITED":
            return [
                (
                    "Ashok Leyland Trucks",
                    "Truck portfolio",
                    "Medium and heavy commercial trucks",
                    ("trucks", "truck range", "gvw", "gtw"),
                    [
                        "Distribution",
                        "Long-haul transport",
                        "Construction",
                        "Tractor-trailer operations",
                    ],
                ),
                (
                    "Ashok Leyland Buses",
                    "Bus portfolio",
                    "Passenger buses",
                    ("buses", "bus", "9 to 80 seats"),
                    ["Public transport", "Staff transport", "School transport"],
                ),
                (
                    "Ashok Leyland Light Commercial Vehicles",
                    "LCV portfolio",
                    "Light commercial vehicles",
                    ("light commercial vehicles", "lcvs", "2t gvw"),
                    ["Last-mile delivery", "Urban logistics", "Regional distribution"],
                ),
                (
                    "Ashok Leyland Defense and Special Applications",
                    "Special applications",
                    "Defense and special application vehicles",
                    ("defense", "special applications"),
                    ["Defense mobility", "Special applications"],
                ),
                (
                    "Ashok Leyland Boss 1218 Electric",
                    "Electric truck",
                    "ICV electric truck",
                    ("boss 1218 electric",),
                    ["Urban freight", "Regional distribution"],
                ),
                (
                    "Ashok Leyland AVTR 55T Electric Tractor",
                    "Electric tractor",
                    "55T electric tractor",
                    ("avtr 55t electric tractor",),
                    ["Heavy freight", "Tractor-trailer operations"],
                ),
            ]
        if maker == "BHARATBENZ":
            return [
                (
                    "BharatBenz MDT",
                    "Truck portfolio",
                    "Medium duty trucks",
                    ("mdt", "10-19 tonnes", "medium duty"),
                    ["Regional logistics", "Cargo transport"],
                ),
                (
                    "BharatBenz HDT R",
                    "Truck portfolio",
                    "Heavy duty rigid trucks",
                    ("hdt r", "28-48 tonnes"),
                    ["Long-haul transport", "Rigid haulage"],
                ),
                (
                    "BharatBenz HDT RT",
                    "Truck portfolio",
                    "Heavy duty rigid tipper trucks",
                    ("hdt rt",),
                    ["Construction", "Tipper operations"],
                ),
                (
                    "BharatBenz HDT C",
                    "Truck portfolio",
                    "Heavy duty construction trucks",
                    ("hdt c", "19-35 tonnes"),
                    ["Construction", "Mining support"],
                ),
                (
                    "BharatBenz HDT T",
                    "Truck portfolio",
                    "Heavy duty tractors",
                    ("hdt t", "40-55 tonnes"),
                    ["Long-haul transport", "Tractor-trailer operations"],
                ),
                (
                    "BharatBenz Bus Chassis Family",
                    "Bus family",
                    "School, staff, medium duty and heavy duty bus chassis",
                    ("school bus", "staff bus", "bus chassis"),
                    ["School transport", "Staff transport", "Passenger mobility"],
                ),
            ]
        return [
            (
                f"{maker} Commercial Vehicle Portfolio",
                "OEM portfolio",
                "Commercial vehicle portfolio",
                ("truck", "bus", "vehicle", "commercial", "electric"),
                ["Commercial mobility"],
            )
        ]

    def _attributes_from_text(
        self, name: str, text: str, source_url: str, use_cases: list[str]
    ) -> dict[str, FactValue]:
        lowered = text.lower()
        powertrain = (
            "Battery electric"
            if "electric" in name.lower() or "electric" in lowered
            else "Commercial vehicle platform"
        )
        attrs = {
            "Powertrain": self._fact(powertrain, source_url, 82, text[:280]),
            "Use Cases": self._fact(", ".join(use_cases), source_url, 82, text[:280]),
            "Strategy Signal": self._fact(self._strategy_signal(text), source_url, 80, text[:280]),
        }
        gvw = self._range_phrase(text, ("gvw", "gtw", "tons", "tonnes", "seats"))
        if gvw:
            attrs["GVW/GTW"] = self._fact(gvw, source_url, 78, text[:280])
        return attrs

    def _features_from_text(self, text: str) -> list[str]:
        features = []
        lowered = text.lower()
        for term, label in (
            ("total cost of ownership", "Total cost of ownership focus"),
            ("reliability", "Reliability positioning"),
            ("safety", "Safety positioning"),
            ("electric", "Electric mobility signal"),
            ("local market", "Local operating-condition fit"),
        ):
            if term in lowered:
                features.append(label)
        return features or ["Official portfolio evidence discovered"]

    def _strategy_signal(self, text: str) -> str:
        lowered = text.lower()
        if "total cost of ownership" in lowered or "tco" in lowered:
            return "Portfolio positioned around operating economics and fleet productivity."
        if "wide range of applications" in lowered:
            return "Portfolio positioned around broad application coverage."
        if "tailored" in lowered:
            return "Portfolio positioned around market-specific operating conditions."
        return "Official source confirms commercial vehicle portfolio presence."

    def _range_phrase(self, text: str, keywords: tuple[str, ...]) -> str | None:
        sentences = [part.strip() for part in text.replace(";", ".").split(".") if part.strip()]
        for sentence in sentences:
            lowered = sentence.lower()
            if any(keyword in lowered for keyword in keywords) and any(
                char.isdigit() for char in sentence
            ):
                return sentence[:220]
        return None

    def _fact(self, value: str, source: str, evidence_weight: int, evidence: str) -> FactValue:
        return FactValue(
            value=value, source=source, evidence_weight=evidence_weight, evidence_text=evidence
        )

    def _dedupe_products(self, products: list[ExtractedProduct]) -> list[ExtractedProduct]:
        unique: dict[str, ExtractedProduct] = {}
        for product in products:
            unique.setdefault(product.product_name, product)
        return list(unique.values())


import re
import os
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

try:
    import fitz
except ModuleNotFoundError:  # pragma: no cover - depends on optional runtime install
    fitz = None

from app.core.config import get_settings
from app.schemas.research import DiscoveredSource, RawDocument


class WebReader:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.raw_dir = Path(self.settings.storage_root) / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    async def read(self, source: DiscoveredSource) -> RawDocument:
        text = source.seed_text or ""
        if self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST"):
            try:
                async with httpx.AsyncClient(timeout=12, follow_redirects=True) as client:
                    response = await client.get(source.source_url)
                    response.raise_for_status()
                    text = self._html_to_text(response.text) or text
            except Exception:
                text = (
                    text
                    or f"Live fetch failed for {source.source_url}; no cached source text available."
                )

        filename = self._safe_name(source.title) + ".txt"
        path = self.raw_dir / filename
        path.write_text(text, encoding="utf-8")
        return RawDocument(
            source_url=source.source_url,
            raw_text=text,
            metadata={
                "title": source.title,
                "raw_path": str(path),
                "manufacturer": source.manufacturer,
                "source_type": source.source_type.value,
            },
        )

    def _html_to_text(self, html: str) -> str:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        return "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())

    def _safe_name(self, value: str) -> str:
        return re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_").lower()


class PDFReader(WebReader):
    async def read(self, source: DiscoveredSource) -> RawDocument:
        text = source.seed_text or ""
        if self.settings.enable_live_fetch and not os.getenv("PYTEST_CURRENT_TEST"):
            try:
                async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
                    response = await client.get(source.source_url)
                    response.raise_for_status()
                    text = self._pdf_to_text(response.content) or text
            except Exception:
                text = (
                    text
                    or f"Live PDF fetch failed for {source.source_url}; no cached source text available."
                )

        filename = self._safe_name(source.title) + ".txt"
        path = self.raw_dir / filename
        path.write_text(text, encoding="utf-8")
        return RawDocument(
            source_url=source.source_url,
            raw_text=text,
            metadata={
                "title": source.title,
                "raw_path": str(path),
                "manufacturer": source.manufacturer,
                "source_type": source.source_type.value,
            },
        )

    def _pdf_to_text(self, content: bytes) -> str:
        if fitz is None:
            return ""
        with fitz.open(stream=content, filetype="pdf") as doc:
            return "\n".join(
                page.get_text("text").strip() for page in doc if page.get_text("text").strip()
            )


import re

from app.schemas.research import RawDocument, UpcomingModel


# Only accept sources that are clearly official OEM press/media/investor content
ACCEPTED_SOURCE_TERMS = (
    "press",
    "newsroom",
    "investor",
    "media-center",
    "media-release",
    "media_center",
    "press-release",
    "press_release",
    "auto-expo",
    "autoexpo",
    "auto_expo",
    "auto-show",
    "investor-relations",
    "ir.tatamotors",
    "ir.ashokleyland",
)

# Tier-1 OEM domains that are always accepted
ACCEPTED_OEM_DOMAINS = (
    "tatamotors.com",
    "ashokleyland.com",
    "bharatbenz.com",
    "daimler-india.com",
    "volvocars.com",
    "volvotrucks.com",
    "volvobuses.com",
    "scania.com",
    "mahindra.com",
    "eicher.in",
    "vectus.in",
    "eichers.in",
    "man.eu",
    "man.india",
    "forcemotors.com",
    "smlisuzu.com",
    "piaggio.com",
    "bajaj.com",
    "maruti.co.in",
    "isuzu.com",
    "isuzutrucks.co.in",
    "smltrucks.com",
    "jbm.in",
    "olaelectric.com",
    "ampere.live",
    "etergo.com",
    "euler.motors",
    "altigreenenergy.com",
    "evey.in",
    "switch-mobility.com",
    "electriclogitics.com",
)

# Source terms that indicate blogs, speculation, or unreliable content — always reject
REJECT_URL_TERMS = (
    "blog",
    "forum",
    "news-article",
    "speculation",
    "rumor",
    "whatsapp",
    "reddit",
    "quora",
    "facebook",
    "twitter",
    "instagram",
    "comment",
    "opinion",
)

# Patterns that indicate official upcoming model announcements
UPCOMING_TERMS = re.compile(
    r"\b(upcoming|future|expected launch|will launch|to launch|showcased|"
    r"prototype|concept|auto expo|auto show|unveil(?:ed)?|next-generation|"
    r"next generation|scheduled launch|planned launch|roadmap|ev roadmap)\b",
    re.IGNORECASE,
)
PRODUCT_TERMS = re.compile(
    r"\b(truck|bus|tractor|tipper|pickup|van|ev|electric vehicle|"
    r"commercial vehicle|hydrogen|fuel cell|battery electric)\b",
    re.IGNORECASE,
)

# Terms indicating content that must be rejected (navigation pollution etc.)
REJECT_TERMS = re.compile(
    r"\b(latest news|see more|workshop|training programme|sign in|"
    r"buy trucks|popular trucks|about us|contact us|rumor|speculation|"
    r"blog|forum|read more|subscribe|newsletter|launched in [a-z]+ \d{4})\b",
    re.IGNORECASE,
)

# Confidence levels by source class
SOURCE_CONFIDENCE_MAP = {
    "press": 90,
    "newsroom": 90,
    "investor": 88,
    "auto-expo": 85,
    "autoexpo": 85,
    "media-center": 85,
    "media_center": 85,
}


class UpcomingModelAgent:
    """Extract upcoming model announcements from official OEM sources only.

    Acceptance criteria (Phase-4/5):
    - Source URL must be from an accepted OEM domain OR contain accepted source terms.
    - Source must NOT contain any reject URL terms (blogs, forums, speculation).
    - Sentence must contain an upcoming/launch term AND a product type term.
    - Sentence must NOT match reject content patterns.
    - Maximum 5 upcoming models returned per OEM (highest confidence first).
    """

    def extract(self, oem: str, documents: list[RawDocument]) -> list[UpcomingModel]:
        rows: dict[str, UpcomingModel] = {}

        for doc in documents:
            if not self._allowed_source(doc.source_url):
                continue

            source_confidence = self._source_confidence(doc.source_url)
            text = " ".join(doc.raw_text.split())

            for sentence in re.split(r"(?<=[.!?])\s+", text):
                if not self._valid_sentence(sentence):
                    continue

                name = self._extract_name(oem, sentence)
                if name in rows:
                    # Keep the higher-confidence record
                    if source_confidence > rows[name].confidence:
                        rows[name] = self._build_model(
                            name, sentence, doc.source_url, source_confidence
                        )
                    continue

                rows[name] = self._build_model(name, sentence, doc.source_url, source_confidence)

        # Sort by confidence, return top 5
        sorted_models = sorted(rows.values(), key=lambda m: m.confidence, reverse=True)
        return sorted_models[:5]

    # ──────────────────────────────────────────────────────────────────────
    # Source acceptance
    # ──────────────────────────────────────────────────────────────────────

    def _allowed_source(self, url: str) -> bool:
        lowered = url.lower()
        # Reject known bad patterns first
        if any(term in lowered for term in REJECT_URL_TERMS):
            return False
        # Accept if it's a known OEM domain
        if any(domain in lowered for domain in ACCEPTED_OEM_DOMAINS):
            return True
        # Accept if it contains accepted press/media source terms
        if any(term in lowered for term in ACCEPTED_SOURCE_TERMS):
            return True
        return False

    def _source_confidence(self, url: str) -> int:
        lowered = url.lower()
        for term, conf in SOURCE_CONFIDENCE_MAP.items():
            if term in lowered:
                return conf
        # Default OEM page confidence
        if any(domain in lowered for domain in ACCEPTED_OEM_DOMAINS):
            return 80
        return 70

    # ──────────────────────────────────────────────────────────────────────
    # Sentence-level validation
    # ──────────────────────────────────────────────────────────────────────

    def _valid_sentence(self, sentence: str) -> bool:
        return (
            20 <= len(sentence) <= 400
            and bool(UPCOMING_TERMS.search(sentence))
            and bool(PRODUCT_TERMS.search(sentence))
            and not REJECT_TERMS.search(sentence)
        )

    # ──────────────────────────────────────────────────────────────────────
    # Model building
    # ──────────────────────────────────────────────────────────────────────

    def _build_model(
        self,
        name: str,
        sentence: str,
        source_url: str,
        confidence: int,
    ) -> UpcomingModel:
        return UpcomingModel(
            name=name,
            vehicle_type=self._vehicle_type(sentence),
            powertrain=self._powertrain(sentence),
            expected_launch=self._launch_date(sentence),
            description=sentence[:280],
            source_url=source_url,
            confidence=confidence,
        )

    def _extract_name(self, oem: str, sentence: str) -> str:
        # Prefer a model name pattern like "Tata Prima XL" or "BharatBenz 5532T"
        match = re.search(r"\b([A-Z][A-Za-z]+(?:\s+[A-Z0-9][A-Za-z0-9.\-]+){1,4})\b", sentence)
        if match:
            candidate = match.group(1).strip()
            # Only use if it's not a generic phrase
            generic = {
                "Auto Expo",
                "Upcoming Model",
                "Commercial Vehicle",
                "Electric Vehicle",
                "New Launch",
                "Press Release",
            }
            if candidate not in generic and len(candidate) > 5:
                if candidate.lower() != oem.lower():
                    return candidate
        return f"{oem} upcoming commercial vehicle programme"

    def _vehicle_type(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "bus" in lowered or "coach" in lowered:
            return "Bus"
        if "tractor" in lowered and ("trailer" in lowered or "haulage" in lowered):
            return "Tractor"
        if "tipper" in lowered:
            return "Tipper"
        if "pickup" in lowered or "pick-up" in lowered:
            return "Pickup"
        if "electric" in lowered or "ev " in lowered or "battery" in lowered:
            return "Electric Commercial Vehicle"
        if "truck" in lowered:
            return "Commercial Truck"
        return "Commercial Vehicle"

    def _powertrain(self, sentence: str) -> str:
        lowered = sentence.lower()
        if "hydrogen" in lowered or "fuel cell" in lowered:
            return "Hydrogen Fuel Cell"
        if "electric" in lowered or "ev" in lowered or "battery" in lowered:
            return "Battery Electric"
        if "cng" in lowered or "compressed natural gas" in lowered:
            return "CNG"
        if "hybrid" in lowered:
            return "Hybrid"
        return "Internal Combustion / Platform TBD"

    def _launch_date(self, sentence: str) -> str:
        # Try to find a year or quarter
        year_match = re.search(r"\b(202[4-9]|203\d)\b", sentence)
        quarter_match = re.search(r"\bQ[1-4]\s*(?:FY)?(?:20)?\d{2}\b", sentence, re.IGNORECASE)
        if quarter_match:
            return quarter_match.group(0)
        if year_match:
            return year_match.group(0)
        if "launch" in sentence.lower():
            return "Announced launch roadmap — date not confirmed"
        return "Not publicly confirmed"





