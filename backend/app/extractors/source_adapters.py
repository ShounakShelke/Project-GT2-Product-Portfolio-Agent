from dataclasses import dataclass


@dataclass(frozen=True)
class SourceAdapter:
    name: str
    tier: int
    domains: tuple[str, ...]
    supports_products: bool = True
    supports_specs: bool = True
    supports_prices: bool = False
    supports_images: bool = False
    supports_upcoming: bool = False

    def matches(self, url: str) -> bool:
        lowered = url.lower()
        return any(domain in lowered for domain in self.domains)


class SourceAdapterRegistry:
    def __init__(self) -> None:
        self.adapters = (
            SourceAdapter("OEM Product/Brochure Adapter", 1, ("tatamotors", "ashokleyland", "bharatbenz", "volvotrucks", "scania", "eichertrucks"), supports_images=True, supports_upcoming=True),
            SourceAdapter("Government Homologation Adapter", 2, ("vahan", "morth", "icat", "arai", ".gov"), supports_prices=False),
            SourceAdapter("Cardekho Trucks Adapter", 3, ("cardekho", "truckdekho"), supports_prices=True, supports_images=True),
            SourceAdapter("Truck Junction Adapter", 3, ("truckjunction", "tractorjunction"), supports_prices=True, supports_images=True),
            SourceAdapter("91Trucks Adapter", 3, ("91trucks",), supports_prices=True, supports_images=True),
            SourceAdapter("TrucksBuses Adapter", 3, ("trucksbuses",), supports_prices=True, supports_images=True),
            SourceAdapter("Commercial Vehicle India Adapter", 3, ("commercialvehicle",), supports_specs=False, supports_upcoming=True),
            SourceAdapter("Dealer/Distributor Adapter", 4, ("dealer", "distributor", "fleet"), supports_prices=True, supports_images=True),
        )

    def adapter_for(self, url: str) -> SourceAdapter:
        for adapter in self.adapters:
            if adapter.matches(url):
                return adapter
        return SourceAdapter("Generic Fallback Adapter", 4, tuple(), supports_prices=False)
