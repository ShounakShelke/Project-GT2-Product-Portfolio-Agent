from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.schemas.enums import SourceType, VerificationStatus
from app.services.catalog import PRODUCTS, source_for
from app.services.oem_registry import OemProfile, alias_map, load_oem_registry


CRAWL_PATHS = (
    "",
    "products",
    "product",
    "vehicles",
    "trucks",
    "electric",
    "downloads",
    "brochures",
    "media",
    "news",
    "press",
)


@dataclass(frozen=True)
class OemSupportSnapshot:
    oem: str
    registryName: str
    supportLevel: int
    supportLabel: str
    officialDomains: list[str] = field(default_factory=list)
    discoveredUrls: list[str] = field(default_factory=list)
    pdfDiscoveryQueries: list[str] = field(default_factory=list)
    products: list[str] = field(default_factory=list)
    pdfs: int = 0
    pagesCrawled: int = 0
    factsExtracted: int = 0
    coveragePercent: int = 0
    trustPercent: int = 0
    lastCrawl: str | None = None
    nextAction: str = ""


class OemCoverageService:
    """Computes DRAF support maturity without inventing product evidence.

    Registry domains are crawl seeds. Level 5 is reserved for OEMs that have
    usable product facts in the current evidence store or seed knowledge.
    """

    def snapshots(self) -> list[OemSupportSnapshot]:
        aliases = alias_map()
        return [self._snapshot(profile, aliases.get(profile.name.lower(), profile.name)) for profile in load_oem_registry()]

    def discovery_plan(self) -> list[dict]:
        return [
            {
                "oem": row.oem,
                "officialDomains": row.officialDomains,
                "seedUrls": row.discoveredUrls,
                "pdfQueries": row.pdfDiscoveryQueries,
                "maxDepth": 2,
                "domainBoundary": True,
                "incremental": True,
            }
            for row in self.snapshots()
        ]

    def _snapshot(self, profile: OemProfile, canonical_name: str) -> OemSupportSnapshot:
        products = [product for product in PRODUCTS if product["manufacturer"] == canonical_name]
        source_urls = {product["source_url"] for product in products}
        for product in products:
            source_urls.update(
                fact.source
                for fact in product["attributes"].values()
                if fact.verification_status != VerificationStatus.REJECT
            )
        pdf_count = sum(1 for url in source_urls if source_for(url).type == SourceType.PDF)
        fact_count = sum(
            1
            for product in products
            for fact in product["attributes"].values()
            if fact.verification_status != VerificationStatus.REJECT
        )
        discovered_urls = self._crawl_targets(profile.domains)
        level = self._support_level(profile, products, source_urls, fact_count)
        now = datetime.now(timezone.utc).isoformat() if source_urls else None
        return OemSupportSnapshot(
            oem=canonical_name,
            registryName=profile.name,
            supportLevel=level,
            supportLabel=self._support_label(level),
            officialDomains=list(profile.domains),
            discoveredUrls=discovered_urls,
            pdfDiscoveryQueries=self._pdf_queries(profile),
            products=[product["product_name"] for product in products],
            pdfs=pdf_count,
            pagesCrawled=len(source_urls) if source_urls else len(discovered_urls),
            factsExtracted=fact_count,
            coveragePercent=self._coverage_percent(level, fact_count, source_urls),
            trustPercent=self._trust_percent(level, fact_count, source_urls),
            lastCrawl=now,
            nextAction=self._next_action(level),
        )

    def _support_level(
        self,
        profile: OemProfile,
        products: list[dict],
        source_urls: set[str],
        fact_count: int,
    ) -> int:
        if products and source_urls and fact_count:
            return 5
        if source_urls and fact_count:
            return 4
        if products:
            return 3
        if profile.domains:
            return 1
        return 0

    def _support_label(self, level: int) -> str:
        return {
            0: "Configured",
            1: "Discovered",
            2: "Ingested",
            3: "Extracted",
            4: "Retrievable",
            5: "Research Ready",
        }[level]

    def _crawl_targets(self, domains: tuple[str, ...]) -> list[str]:
        urls: list[str] = []
        for domain in domains:
            base = f"https://{domain.strip('/')}"
            for path in CRAWL_PATHS:
                urls.append(base if not path else f"{base}/{path}")
        return urls

    def _pdf_queries(self, profile: OemProfile) -> list[str]:
        return [
            f'site:{domain} filetype:pdf "{profile.name}" brochure OR specification OR catalog'
            for domain in profile.domains
        ]

    def _coverage_percent(self, level: int, fact_count: int, source_urls: set[str]) -> int:
        if level == 0:
            return 0
        if level == 1:
            return 20
        return min(100, 20 + level * 12 + len(source_urls) * 2 + fact_count)

    def _trust_percent(self, level: int, fact_count: int, source_urls: set[str]) -> int:
        if level <= 1:
            return 35 if level == 1 else 0
        return min(100, 45 + level * 8 + len(source_urls) * 2 + fact_count)

    def _next_action(self, level: int) -> str:
        if level == 0:
            return "Add official domain and discovery seeds."
        if level == 1:
            return "Run recursive crawl and PDF ingestion."
        if level == 2:
            return "Parse documents and extract structured facts."
        if level == 3:
            return "Index retrieval units and update the knowledge graph."
        if level == 4:
            return "Validate cross-source evidence for research-ready answers."
        return "Monitor changes and keep evidence fresh."
