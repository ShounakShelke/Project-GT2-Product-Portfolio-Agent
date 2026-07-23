# catalog.py

**Path:** `apps\backend\app\services\catalog.py`

## Imports
- `app.schemas.enums`
- `app.schemas.research`
- `app.services.registry_evidence`

## Classes

## Functions
- `fact`
- `all_sources`
- `source_for`

## Source Code
```python
from app.schemas.enums import SourceType
from app.schemas.research import FactValue, SourceRef


def fact(value: str, source: str, evidence_weight: int, evidence: str) -> FactValue:
    return FactValue(
        value=value, source=source, evidence_weight=evidence_weight, evidence_text=evidence
    )


VOLVO_FM_URL = "https://www.volvotrucks.com/en-en/trucks/electric/volvo-fm-electric.html"
SCANIA_BEV_URL = (
    "https://www.scania.com/group/en/home/products-and-services/trucks/battery-electric-truck.html"
)
TATA_CV_URL = "https://www.tatamotors.com/commercial-vehicles"
TATA_SIGNA_URL = (
    "https://trucks.tatamotors.com/tata-trucks/tractor-trailers/tata-signa-5530s-4x2/overview.aspx"
)
TATA_SIGNA_PDF = (
    "https://trucks.tatamotors.com/assets/trucks/files/brochures/2023-10/signa-leaflet.pdf"
)
TATA_TRUCKS_LAUNCH_URL = "https://trucks.tatamotors.com/trucks-launch"
TATA_ACE_EV_PDF = (
    "https://www.tatamotors.com/wp-content/uploads/2023/11/product-note-tata-ace-ev.pdf"
)
TATA_ACE_EV_BROCHURE = "https://smalltrucks.tatamotors.com/assets/smalltrucks/files/2025-01/ace_ev_brochure_hr_rgp_lowres.pdf?VersionId=LAT9H7Pg5V8JAUXFIo7na5ymc3bpMwbh"


OFFICIAL_SOURCES: dict[str, SourceRef] = {
    VOLVO_FM_URL: SourceRef(
        title="Volvo FM Electric Product Page",
        url=VOLVO_FM_URL,
        official=True,
        type=SourceType.WEB,
        evidence_weight=96,
        publishedAt="11/10/24",
        lastUpdatedAt="30/05/25",
        accessedAt="2026-06-05",
        snippet="Volvo FM Electric specifications list gross combination weight up to 65 tonnes, battery capacity 360-540 kWh, range up to 470 km, and CCS charging at 350 kW from 20-80% in around 65 minutes.",
    ),
    SCANIA_BEV_URL: SourceRef(
        title="Scania Group - Electric trucks",
        url=SCANIA_BEV_URL,
        official=True,
        type=SourceType.WEB,
        evidence_weight=96,
        accessedAt="2026-06-05",
        snippet="Scania lists battery-electric truck technical specifications including power, batteries, charging, range and GTW.",
    ),
    TATA_CV_URL: SourceRef(
        title="Tata Motors - Commercial Vehicles",
        url=TATA_CV_URL,
        official=True,
        type=SourceType.WEB,
        evidence_weight=90,
        accessedAt="2026-06-05",
        snippet="Tata Motors describes its commercial vehicle portfolio and zero-emission commercial mobility focus.",
    ),
    TATA_SIGNA_URL: SourceRef(
        title="Tata Trucks - Tata Signa 5530.S",
        url=TATA_SIGNA_URL,
        official=True,
        type=SourceType.WEB,
        evidence_weight=92,
        accessedAt="2026-06-05",
        snippet="Official Tata Trucks product page for Tata Signa 5530.S tractor-trailer.",
    ),
    TATA_SIGNA_PDF: SourceRef(
        title="Tata Motors - Signa 5530.S leaflet",
        url=TATA_SIGNA_PDF,
        official=True,
        type=SourceType.PDF,
        evidence_weight=94,
        accessedAt="2026-06-05",
        snippet="Tata Signa leaflet lists model Signa 5530.S and gross vehicle weight of 55,000 kg.",
    ),
    TATA_TRUCKS_LAUNCH_URL: SourceRef(
        title="Tata Trucks - Next-generation trucks launch",
        url=TATA_TRUCKS_LAUNCH_URL,
        official=True,
        type=SourceType.WEB,
        evidence_weight=88,
        accessedAt="2026-06-05",
        snippet="Tata launched Tata Trucks.ev, India's widest electric truck range based on I-MOEV architecture.",
    ),
    TATA_ACE_EV_PDF: SourceRef(
        title="Tata Motors - Tata Ace EV product note",
        url=TATA_ACE_EV_PDF,
        official=True,
        type=SourceType.PDF,
        evidence_weight=94,
        accessedAt="2026-06-05",
        snippet="Official Tata Ace EV product note lists certified range, GVW, payload and EVOGEN powertrain details.",
    ),
    TATA_ACE_EV_BROCHURE: SourceRef(
        title="Tata Motors - Tata Ace EV brochure",
        url=TATA_ACE_EV_BROCHURE,
        official=True,
        type=SourceType.PDF,
        evidence_weight=90,
        accessedAt="2026-06-05",
        snippet="Official Tata Ace EV brochure lists battery capacity as 21.3 kWh and payload as 600 kg.",
    ),
}


PRODUCTS = [
    {
        "manufacturer": "Volvo Trucks",
        "product_name": "Volvo FM Electric",
        "category": "Heavy-duty truck",
        "vehicle_type": "Electric rigid / tractor truck",
        "powertrain": "Battery electric",
        "source_url": VOLVO_FM_URL,
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                VOLVO_FM_URL,
                96,
                "Volvo FM Electric is listed under Volvo electric trucks.",
            ),
            "Power": fact(
                "Up to 540 kW total output",
                VOLVO_FM_URL,
                94,
                "Volvo states a maximum total output power of 540 kW.",
            ),
            "Transmission": fact(
                "I-Shift transmission for electric trucks",
                VOLVO_FM_URL,
                91,
                "Volvo describes the FM Electric with I-Shift transmission for electric trucks.",
            ),
            "Use Cases": fact(
                "Grocery deliveries, container transport, crane services, urban and regional operations",
                VOLVO_FM_URL,
                90,
                "Volvo lists high-capacity grocery deliveries, container transportation and crane services.",
            ),
            "Range": fact(
                "Up to 470 km",
                VOLVO_FM_URL,
                94,
                "Volvo FM Electric specifications list range up to 470 km.",
            ),
            "Battery Capacity": fact(
                "360-540 kWh, 4-6 batteries",
                VOLVO_FM_URL,
                94,
                "Volvo FM Electric specifications list battery capacity of 360-540 kWh with 4-6 batteries.",
            ),
            "GVW/GTW": fact(
                "Gross Combination Weight up to 65 tonnes",
                VOLVO_FM_URL,
                94,
                "Volvo FM Electric specifications list gross combination weight up to 65 tonnes.",
            ),
            "Charging": fact(
                "CCS 350 kW, 20-80% in around 65 min",
                VOLVO_FM_URL,
                94,
                "Volvo FM Electric specifications list CCS charging at 350 kW from 20-80% in around 65 minutes.",
            ),
            "Usable Battery Energy": fact(
                "Up to 460 kWh",
                VOLVO_FM_URL,
                92,
                "Volvo FM Electric specifications list usable battery energy up to 460 kWh.",
            ),
        },
        "use_cases": [
            "Regional distribution",
            "Urban high-capacity transport",
            "Container transport",
            "Crane services",
        ],
        "features": [
            "Electric driveline",
            "I-Shift electric transmission",
            "Dedicated electromobility services",
        ],
    },
    {
        "manufacturer": "Volvo Trucks",
        "product_name": "Volvo FH Electric",
        "category": "Heavy-duty truck",
        "vehicle_type": "Electric long-haul / regional truck",
        "powertrain": "Battery electric",
        "source_url": "https://www.volvotrucks.com/en-en/trucks/electric.html",
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                "https://www.volvotrucks.com/en-en/trucks/electric.html",
                85,
                "Volvo includes FH Electric in its electric trucks range.",
            ),
            "Use Cases": fact(
                "Regional and long-haul transport",
                "https://www.volvotrucks.com/en-en/trucks/electric.html",
                80,
                "Volvo positions FH Electric for heavier transport missions.",
            ),
        },
        "use_cases": ["Regional transport", "Long-haul transport"],
        "features": ["Electric heavy-duty platform"],
    },
    {
        "manufacturer": "Volvo Trucks",
        "product_name": "Volvo FL Electric",
        "category": "Distribution truck",
        "vehicle_type": "Electric rigid truck",
        "powertrain": "Battery electric",
        "source_url": "https://www.volvotrucks.com/en-en/trucks/electric.html",
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                "https://www.volvotrucks.com/en-en/trucks/electric.html",
                85,
                "Volvo includes FL Electric in its electric range.",
            ),
            "Use Cases": fact(
                "Urban distribution and municipal operations",
                "https://www.volvotrucks.com/en-en/trucks/electric.html",
                78,
                "Volvo positions lighter electric trucks for city operations.",
            ),
        },
        "use_cases": ["Urban distribution", "Municipal operations"],
        "features": ["Low-noise zero-tailpipe-emission operations"],
    },
    {
        "manufacturer": "Scania",
        "product_name": "Scania Battery Electric Truck",
        "category": "Heavy-duty truck platform",
        "vehicle_type": "Configurable electric rigid / tractor truck",
        "powertrain": "Battery electric",
        "source_url": SCANIA_BEV_URL,
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                SCANIA_BEV_URL,
                96,
                "Scania describes a consolidated battery electric truck platform.",
            ),
            "Wheel Configuration": fact(
                "A/B 4x2, A/B 6x2, B 6x2*4, A/B 6x4, B 8x4*4",
                SCANIA_BEV_URL,
                96,
                "Scania technical specifications list wheel configurations.",
            ),
            "Cab Options": fact(
                "L, P, G, R, S",
                SCANIA_BEV_URL,
                96,
                "Scania technical specifications list cab options.",
            ),
            "Power": fact(
                "Continuous 210-450 kW depending on electric machine",
                SCANIA_BEV_URL,
                95,
                "Scania lists EM C1-2, C1-4 and C3-6 electric propulsion power levels.",
            ),
            "Battery Capacity": fact(
                "240, 320, 400, 480 or 560 kWh usable capacity",
                SCANIA_BEV_URL,
                95,
                "Scania lists usable battery capacity options.",
            ),
            "Range": fact(
                "Up to 560 km at 29 t GTW, 515 km at 42 t GTW, 360 km at 64 t GTW",
                SCANIA_BEV_URL,
                95,
                "Scania technical specifications list maximum possible range by GTW.",
            ),
            "Charging": fact(
                "CCS2 375 kW/500 A DC, fully charged in 90 min at 375 kW for 560 kWh usable capacity",
                SCANIA_BEV_URL,
                94,
                "Scania technical specifications list CCS2 charging.",
            ),
            "GVW/GTW": fact(
                "Technical GTW max 74 t",
                SCANIA_BEV_URL,
                94,
                "Scania technical specifications list technical GTW max 74 t.",
            ),
        },
        "use_cases": [
            "Urban distribution",
            "Regional distribution",
            "Construction",
            "Refuse",
            "Tractor operations",
        ],
        "features": [
            "Configurable battery capacity",
            "Multiple cab choices",
            "Fast CCS2 charging",
            "PTO options",
        ],
    },
    {
        "manufacturer": "Scania",
        "product_name": "Scania 45R Electric",
        "category": "Heavy-duty electric truck",
        "vehicle_type": "Electric R-series configuration",
        "powertrain": "Battery electric",
        "source_url": SCANIA_BEV_URL,
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                SCANIA_BEV_URL,
                90,
                "Scania electric trucks include R cab options and high-power electric machines.",
            ),
            "Cab Options": fact(
                "R cab available",
                SCANIA_BEV_URL,
                90,
                "Scania technical specifications list R among cab options.",
            ),
            "Power": fact(
                "Up to 450 kW continuous with EM C3-6",
                SCANIA_BEV_URL,
                88,
                "Scania technical specifications list EM C3-6 at 400/450 kW.",
            ),
            "Battery Capacity": fact(
                "Up to 560 kWh usable capacity",
                SCANIA_BEV_URL,
                88,
                "Scania lists 560 kWh usable capacity option.",
            ),
            "Range": fact(
                "Up to 360 km at 64 t GTW or higher at lower GTW",
                SCANIA_BEV_URL,
                88,
                "Scania range table lists 360 km at 64 t GTW and higher ranges at lower GTW.",
            ),
            "Charging": fact(
                "CCS2 375 kW/500 A DC",
                SCANIA_BEV_URL,
                88,
                "Scania technical specifications list CCS2 375 kW charging.",
            ),
            "GVW/GTW": fact(
                "Technical GTW max 74 t",
                SCANIA_BEV_URL,
                86,
                "Scania technical specifications list technical GTW max 74 t.",
            ),
        },
        "use_cases": ["Regional haul", "Heavy distribution", "Configured fleet operations"],
        "features": ["R cab option", "Fast charging", "High usable battery capacity"],
    },
    {
        "manufacturer": "Tata Motors Commercial Vehicles",
        "product_name": "Tata Signa 5530.S",
        "category": "Tractor-trailer",
        "vehicle_type": "4x2 prime mover",
        "powertrain": "Diesel",
        "source_url": TATA_SIGNA_PDF,
        "attributes": {
            "Powertrain": fact(
                "Diesel",
                TATA_SIGNA_URL,
                86,
                "Tata Signa 5530.S is listed as a heavy tractor product.",
            ),
            "GVW/GTW": fact(
                "55,000 kg GCW/GVW class",
                TATA_SIGNA_PDF,
                92,
                "The official Signa leaflet lists gross vehicle weight of 55,000 kg.",
            ),
            "Configuration": fact(
                "4x2 tractor-trailer",
                TATA_SIGNA_URL,
                88,
                "Official Tata Trucks URL identifies the Signa 5530.S 4x2 tractor-trailer.",
            ),
            "Use Cases": fact(
                "High-tonnage long-haul tractor-trailer applications",
                TATA_SIGNA_URL,
                84,
                "Tata positions Signa tractor-trailers for heavy-duty freight movement.",
            ),
            "Battery Capacity": fact(
                "REJECT", TATA_SIGNA_URL, 0, "Not applicable to diesel Tata Signa 5530.S."
            ),
            "Charging": fact(
                "REJECT", TATA_SIGNA_URL, 0, "Not applicable to diesel Tata Signa 5530.S."
            ),
        },
        "use_cases": ["High-tonnage freight", "Long-haul logistics", "Tractor-trailer movement"],
        "features": ["Signa cabin", "Heavy GCW class", "Tata CV service ecosystem"],
    },
    {
        "manufacturer": "Tata Motors Commercial Vehicles",
        "product_name": "Tata Prima E.55S",
        "category": "Electric prime mover",
        "vehicle_type": "Battery electric tractor",
        "powertrain": "Battery electric",
        "source_url": TATA_TRUCKS_LAUNCH_URL,
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                TATA_TRUCKS_LAUNCH_URL,
                86,
                "Tata launched Tata Trucks.ev based on I-MOEV architecture.",
            ),
            "Use Cases": fact(
                "Zero-emission freight transport",
                TATA_TRUCKS_LAUNCH_URL,
                82,
                "Tata electric truck announcements focus on freight decarbonisation.",
            ),
            "GVW/GTW": fact(
                "55-tonne class indicated by E.55S naming and official fleet delivery announcements",
                TATA_TRUCKS_LAUNCH_URL,
                70,
                "Official Tata materials reference Prima E.55S in electric truck portfolio context.",
            ),
        },
        "use_cases": ["Zero-emission freight", "Fleet decarbonisation"],
        "features": ["I-MOEV architecture", "Electric prime mover"],
    },
    {
        "manufacturer": "Tata Motors Commercial Vehicles",
        "product_name": "Tata Ultra E.12",
        "category": "Electric truck",
        "vehicle_type": "Battery electric medium truck",
        "powertrain": "Battery electric",
        "source_url": TATA_TRUCKS_LAUNCH_URL,
        "attributes": {
            "Powertrain": fact(
                "Battery electric",
                TATA_TRUCKS_LAUNCH_URL,
                80,
                "Tata Trucks.ev range covers multiple commercial vehicle classes.",
            ),
            "Use Cases": fact(
                "Urban and regional clean logistics",
                TATA_TRUCKS_LAUNCH_URL,
                72,
                "Tata positions electric trucks for sustainable commercial transport.",
            ),
        },
        "use_cases": ["Urban logistics", "Regional distribution"],
        "features": ["Electric truck platform"],
    },
    {
        "manufacturer": "Tata Motors Commercial Vehicles",
        "product_name": "Tata Ace EV",
        "category": "Small commercial vehicle",
        "vehicle_type": "Battery electric last-mile truck",
        "powertrain": "Battery electric",
        "source_url": TATA_ACE_EV_PDF,
        "attributes": {
            "Powertrain": fact(
                "EVOGEN battery-electric powertrain",
                TATA_ACE_EV_PDF,
                92,
                "The official Tata Ace EV product note identifies Ace EV as featuring Tata Motors' EVOGEN powertrain.",
            ),
            "Range": fact(
                "154 km certified range",
                TATA_ACE_EV_PDF,
                92,
                "The official Tata Ace EV product note states a certified range of 154 km on a single charge.",
            ),
            "GVW/GTW": fact(
                "1,840 kg gross vehicle weight",
                TATA_ACE_EV_PDF,
                90,
                "The official Tata Ace EV product note technical specifications list gross vehicle weight as 1840 kg.",
            ),
            "Payload": fact(
                "600 kg payload",
                TATA_ACE_EV_PDF,
                90,
                "The official Tata Ace EV product note technical specifications list payload as 600 kg.",
            ),
            "Battery Capacity": fact(
                "21.3 kWh LFP battery",
                TATA_ACE_EV_BROCHURE,
                86,
                "The official Tata Ace EV brochure lists battery capacity as 21.3 kWh.",
            ),
            "Use Cases": fact(
                "Last-mile delivery and urban e-cargo logistics",
                TATA_ACE_EV_PDF,
                88,
                "Tata positions Ace EV for e-cargo and last-mile delivery operations.",
            ),
            "Charging": fact(
                "REJECT",
                TATA_ACE_EV_PDF,
                0,
                "Charging time is not accepted in the current source-backed MVP data.",
            ),
            "Power": fact(
                "REJECT",
                TATA_ACE_EV_PDF,
                0,
                "Motor output is not accepted in the current source-backed MVP data.",
            ),
            "Torque": fact(
                "REJECT",
                TATA_ACE_EV_PDF,
                0,
                "Torque is not accepted in the current source-backed MVP data.",
            ),
        },
        "use_cases": ["Last-mile delivery", "Urban logistics"],
        "features": [
            "EVOGEN powertrain",
            "Certified 154 km range",
            "600 kg payload",
            "Urban e-cargo operations",
        ],
    },
]


MANUFACTURERS = [
    {
        "name": "Volvo Trucks",
        "official_domain": "volvotrucks.com",
        "products": ["Volvo FM Electric", "Volvo FH Electric", "Volvo FL Electric"],
    },
    {
        "name": "Scania",
        "official_domain": "scania.com",
        "products": ["Scania Battery Electric Truck", "Scania 45R Electric"],
    },
    {
        "name": "Tata Motors Commercial Vehicles",
        "official_domain": "tatamotors.com",
        "products": ["Tata Signa 5530.S", "Tata Prima E.55S", "Tata Ultra E.12", "Tata Ace EV"],
    },
]


SOURCE_TEXT: dict[str, str] = {
    VOLVO_FM_URL: (
        "Volvo FM Electric official source. Heavy-duty electric truck for grocery deliveries, "
        "container transportation, crane services and urban or regional work. Volvo states "
        "five motor power levels with maximum total output power of 540 kW and I-Shift "
        "transmission for electric trucks. Specifications list gross combination weight up "
        "to 65 tonnes, battery capacity 360-540 kWh with 4-6 batteries, range up to 470 km, "
        "CCS charging at 350 kW from 20-80% in around 65 minutes, and usable battery energy "
        "up to 460 kWh."
    ),
    SCANIA_BEV_URL: (
        "Scania official electric trucks source. Technical specifications include wheel "
        "configurations A/B 4x2, A/B 6x2, B 6x2*4, A/B 6x4, B 8x4*4; cab options L, P, G, R, S; "
        "electric propulsion continuous 210 to 450 kW; battery capacity options 240, 320, 400, "
        "480 or 560 kWh usable capacity; maximum possible range up to 560 km at 29 t GTW, "
        "515 km at 42 t GTW, 360 km at 64 t GTW; CCS2 375 kW/500 A DC charging; technical GTW max 74 t."
    ),
    TATA_CV_URL: (
        "Tata Motors commercial vehicles official source. Tata Motors describes commercial "
        "vehicle ranges including small trucks for first and last-mile transportation and "
        "states it leads adoption of zero-emission technologies for mobility solutions."
    ),
    TATA_SIGNA_URL: (
        "Tata Trucks official product page for Tata Signa 5530.S 4x2 tractor-trailer. "
        "The vehicle belongs to Tata's heavy tractor-trailer range for freight movement."
    ),
    TATA_SIGNA_PDF: (
        "Tata Signa official leaflet text. Model Signa 5530.S. Technical specifications list "
        "gross vehicle weight 55,000 kg. Tata Motors official truck leaflet."
    ),
    TATA_TRUCKS_LAUNCH_URL: (
        "Tata Trucks official launch source. Tata launched Tata Trucks.ev, India's widest "
        "electric truck range, based on I-MOEV Architecture - Intelligent Modular Electric "
        "Vehicle Architecture, as part of a next-generation portfolio spanning 7 to 55 tonnes."
    ),
    TATA_ACE_EV_PDF: (
        "Tata Ace EV official product note. The Ace EV features Tata Motors EVOGEN "
        "powertrain, certified range of 154 km on a single charge, gross vehicle weight "
        "1840 kg, payload 600 kg, and e-cargo last-mile delivery positioning."
    ),
}


def all_sources() -> list[SourceRef]:
    return list(OFFICIAL_SOURCES.values())


def source_for(url: str) -> SourceRef:
    if url in OFFICIAL_SOURCES:
        return OFFICIAL_SOURCES[url]
    from app.services.registry_evidence import OFFICIAL_EVIDENCE_SEEDS

    for rows in OFFICIAL_EVIDENCE_SEEDS.values():
        for row in rows:
            if row["url"] == url:
                return SourceRef(
                    title=row["title"],
                    url=url,
                    official=True,
                    type=SourceType(row["type"]),
                    evidence_weight=84,
                    accessedAt="2026-06-08",
                    snippet=row["text"][:280],
                )
    return SourceRef(
        title=url,
        url=url,
        official=True,
        type=SourceType.WEB,
        evidence_weight=75,
        accessedAt="2026-06-05",
    )

```
