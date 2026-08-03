# registry_evidence.py

**Path:** `apps\backend\app\services\registry_evidence.py`

## Imports
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.oem_registry`

## Classes

## Functions
- `registry_evidence_sources`
- `_domains_by_canonical_name`

## Source Code
```python
from app.schemas.enums import SourceLevel, SourceType
from app.schemas.research import DiscoveredSource
from app.services.oem_registry import alias_map, load_oem_registry


OFFICIAL_EVIDENCE_SEEDS: dict[str, list[dict[str, str]]] = {
    "ASHOK LEYLAND LIMITED": [
        {
            "url": "https://ashokleyland.com/in/aboutus",
            "title": "Ashok Leyland - About Us",
            "type": SourceType.WEB.value,
            "text": (
                "Ashok Leyland official about-us source. Ashok Leyland Limited is described as a major commercial "
                "vehicle manufacturer and bus manufacturer with a diversified commercial vehicle portfolio. The source "
                "describes products suitable for a wide range of applications and says the company understands customers "
                "and local market conditions. Product families include trucks, buses, light commercial vehicles, defense "
                "and special application vehicles, and power solutions."
            ),
        },
        {
            "url": "https://www.ashokleyland.com/backend/wp-content/uploads/2024/10/12M_Feb23.pdf",
            "title": "Ashok Leyland - Corporate Product Overview",
            "type": SourceType.PDF.value,
            "text": (
                "Ashok Leyland official corporate overview source. The portfolio covers trucks from around 2T GVW to "
                "55T GTW, buses from 9 to 80 seats, vehicles for defense and special applications, and diesel engines "
                "for industrial, genset and marine applications. The document also states that Ashok Leyland launched "
                "the first Indian electric bus."
            ),
        },
        {
            "url": "https://www.ashokleyland.com/backend/wp-content/uploads/2024/10/49BillionE.pdf",
            "title": "Ashok Leyland - Electric Truck Delivery Release",
            "type": SourceType.PDF.value,
            "text": (
                "Ashok Leyland official electric truck release. The release describes the commencement of electric truck "
                "deliveries to BillionE Group. It identifies Boss 1218 Electric as an electric truck in the ICV range and "
                "AVTR 55T Electric Tractor as an electric tractor product. It positions the products around advanced "
                "features, performance, and total cost of ownership."
            ),
        },
    ],
    "BHARATBENZ": [
        {
            "url": "https://www.bharatbenz.com/",
            "title": "BharatBenz - Trucks and Buses",
            "type": SourceType.WEB.value,
            "text": (
                "BharatBenz official source. BharatBenz trucks and buses are tailored for India by Daimler Truck AG. "
                "The product navigation lists trucks including MDT 10-19 tonnes, HDT R 28-48 tonnes, HDT RT 28-48 tonnes, "
                "HDT C 19-35 tonnes, HDT T 40-55 tonnes, and buses including school bus, staff bus, medium duty bus "
                "chassis and heavy duty bus chassis."
            ),
        },
        {
            "url": "https://www.bharatbenz.com/trucks/",
            "title": "BharatBenz - Truck Portfolio",
            "type": SourceType.WEB.value,
            "text": (
                "BharatBenz official truck portfolio source. The truck families include HDT R, HDT RT, HDT C, HDT T, "
                "and MDT. The source positions the portfolio around productivity, optimal total cost of ownership, "
                "fuel efficiency, safety, comfort, reliability, low maintenance costs, and connected trucks and buses."
            ),
        },
        {
            "url": "https://www.daimlertruck.com/en/newsroom/pressrelease/daimler-truck-brand-bharatbenz-reaches-milestone-200000-vehicles-for-the-indian-market-53083444",
            "title": "Daimler Truck - BharatBenz Portfolio Milestone",
            "type": SourceType.WEB.value,
            "text": (
                "Daimler Truck official press release. BHARATBENZ is a subsidiary of Daimler "
                "Truck AG and its BharatBenz commercial vehicle brand is tailored to the Indian commercial vehicle "
                "market. The portfolio includes truck models ranging from 10 to 55 tons for local distribution, long-haul "
                "transport and mining, plus bus models."
            ),
        },
    ],
}

VAHAN_SOURCE = {
    "url": "https://vahan.parivahan.gov.in/vahan4dashboard/",
    "title": "Vahan Dashboard - Government Vehicle Registration Analytics",
    "type": SourceType.WEB.value,
    "text": (
        "Vahan Dashboard is an official Government of India vehicle registration analytics source. "
        "DRAF uses it as a government reference point for vehicle registration and market-presence context "
        "alongside official OEM product evidence."
    ),
}


def registry_evidence_sources(manufacturers: list[str]) -> list[DiscoveredSource]:
    sources: list[DiscoveredSource] = []
    registry_domains = _domains_by_canonical_name()
    for maker in manufacturers:
        seed_rows = OFFICIAL_EVIDENCE_SEEDS.get(maker, [])
        if not seed_rows:
            seed_rows = [
                {
                    "url": f"https://{domain}",
                    "title": f"{maker} - Official Website",
                    "type": SourceType.WEB.value,
                    "text": f"DRAF discovered the official domain for {maker}. Detailed product evidence still requires recursive crawl and extraction.",
                }
                for domain in registry_domains.get(maker, [])[:1]
            ]
        seed_rows = [*seed_rows, VAHAN_SOURCE]
        for row in seed_rows:
            sources.append(
                DiscoveredSource(
                    source_url=row["url"],
                    source_type=SourceType(row["type"]),
                    source_level=SourceLevel.OFFICIAL,
                    manufacturer=maker,
                    product_hint=None,
                    title=row["title"],
                    seed_text=row["text"],
                )
            )
    return sources


def _domains_by_canonical_name() -> dict[str, tuple[str, ...]]:
    aliases = alias_map()
    rows: dict[str, tuple[str, ...]] = {}
    for profile in load_oem_registry():
        canonical = aliases.get(profile.name.lower(), profile.name)
        rows[canonical] = profile.domains
    return rows

```
