from dataclasses import dataclass
from urllib.parse import urlparse
from typing import Optional, List, Tuple, Set

from app.services.live_research import LiveResearchService
from app.extractors.source_loader import CompanySourceLoader
from app.services.source_cache import SourceCacheService


@dataclass
class SourceAdapter:
    name: str
    tier: int
    domains: Tuple[str, ...]
    supports_products: bool = True
    supports_specs: bool = True
    supports_prices: bool = False
    supports_images: bool = False
    supports_upcoming: bool = False

    def matches(self, url: str) -> bool:
        lowered = url.lower()
        return any(domain in lowered for domain in self.domains)


class SourceAdapterRegistry:
    def __init__(self, source_file: str = "data/sources/company_product_details.json") -> None:
        self.live_research = LiveResearchService()
        self.source_loader = CompanySourceLoader(source_file)
        self.cache_service = SourceCacheService()

        # Fallback static adapters for non-OEM sites (like Cardekho, govt sites)
        self.static_adapters = (
            SourceAdapter(
                "Government Homologation Adapter",
                2,
                ("vahan", "morth", "icat", "arai", ".gov"),
                supports_prices=False,
            ),
            SourceAdapter(
                "Cardekho Trucks Adapter",
                3,
                ("cardekho", "truckdekho"),
                supports_prices=True,
                supports_images=True,
            ),
            SourceAdapter(
                "Truck Junction Adapter",
                3,
                ("truckjunction", "tractorjunction"),
                supports_prices=True,
                supports_images=True,
            ),
            SourceAdapter(
                "91Trucks Adapter", 3, ("91trucks",), supports_prices=True, supports_images=True
            ),
            SourceAdapter(
                "TrucksBuses Adapter",
                3,
                ("trucksbuses",),
                supports_prices=True,
                supports_images=True,
            ),
            SourceAdapter(
                "Commercial Vehicle India Adapter",
                3,
                ("commercialvehicle",),
                supports_specs=False,
                supports_upcoming=True,
            ),
            SourceAdapter(
                "Dealer/Distributor Adapter",
                4,
                ("dealer", "distributor", "fleet"),
                supports_prices=True,
                supports_images=True,
            ),
        )

    def adapter_for(self, url: str, manufacturer: Optional[str] = None) -> SourceAdapter:
        """Finds or creates a dynamic adapter for a URL, checking company sources and static lists."""

        # 1. Check if URL matches a known manufacturer domain from our registry
        if manufacturer:
            company_source = self.source_loader.get_source(manufacturer)
            if company_source:
                # Prioritize official sites
                for source_url in company_source.official + company_source.product_pages:
                    parsed = urlparse(source_url)
                    domain = parsed.netloc if parsed.netloc else source_url
                    if domain and domain in url:
                        return SourceAdapter(
                            f"{company_source.company} Official Adapter",
                            1,
                            (domain,),
                            supports_images=True,
                            supports_upcoming=True,
                        )

                # Check brochures or dealer pages
                for source_url in company_source.brochures:
                    parsed = urlparse(source_url)
                    domain = parsed.netloc if parsed.netloc else source_url
                    if domain and domain in url:
                        return SourceAdapter(
                            f"{company_source.company} Brochure Adapter",
                            2,
                            (domain,),
                            supports_images=False,
                            supports_upcoming=False,
                        )

                for source_url in company_source.dealer_pages:
                    parsed = urlparse(source_url)
                    domain = parsed.netloc if parsed.netloc else source_url
                    if domain and domain in url:
                        return SourceAdapter(
                            f"{company_source.company} Dealer Adapter",
                            3,
                            (domain,),
                            supports_images=True,
                            supports_upcoming=False,
                        )

        cached = self.cache_service.get_sources(manufacturer) if manufacturer else None
        if cached:
            dynamic_urls = []
            if cached.official:
                dynamic_urls.append(cached.official)
            dynamic_urls.extend(cached.sources)
            for source_url in dynamic_urls:
                parsed = urlparse(source_url)
                domain = parsed.netloc if parsed.netloc else source_url
                if domain and domain in url:
                    return SourceAdapter(
                        f"{manufacturer} Dynamic Official Adapter",
                        1 if source_url == cached.official else 4,
                        (domain,),
                        supports_images=True,
                        supports_upcoming=True,
                    )

        # 2. Check static non-OEM adapters
        for adapter in self.static_adapters:
            if adapter.matches(url):
                return adapter

        parsed_url = urlparse(url)
        domain = parsed_url.netloc if parsed_url.netloc else url
        return SourceAdapter(f"Dynamic Adapter ({domain})", 4, (domain,), supports_prices=False)

    async def get_or_discover_sources(self, manufacturer: str) -> List[str]:
        """Gets cached sources from registry for an OEM, or discovers them dynamically via search."""
        company_source = self.source_loader.get_source(manufacturer)
        if company_source:
            # Combine and deduplicate URLs
            all_urls: Set[str] = set()
            all_urls.update(company_source.official)
            all_urls.update(company_source.product_pages)
            all_urls.update(company_source.brochures)
            all_urls.update(company_source.dealer_pages)
            all_urls.update(company_source.press_releases)
            all_urls.update(company_source.trusted_sources)

            for vehicle in company_source.vehicles:
                all_urls.update(vehicle.urls)

            if all_urls:
                return list(all_urls)

        # Discover dynamically ONLY if not found in registry
        query = f"{manufacturer} official website commercial vehicles trucks"
        discovered = await self.live_research.search(query, manufacturer)

        urls = []
        for src in discovered:
            if src.source_url not in urls:
                urls.append(src.source_url)
                if str(src.source_level).upper().endswith("OFFICIAL"):
                    self.cache_service.add_official_source(manufacturer, src.source_url)
                else:
                    self.cache_service.add_source(manufacturer, src.source_url)

        return urls

