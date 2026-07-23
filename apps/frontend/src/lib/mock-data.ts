// Mock "database" powering the frontend while the FastAPI backend is disconnected.
// Everything here is deterministic and safe to render.

export type OEM = {
  id: string;
  name: string;
  country: string;
  hq: string;
  segments: string[];
  ev: boolean;
  color: string;
};

export const SUPPORTED_OEMS: OEM[] = [
  {
    id: "tata",
    name: "Tata Motors",
    country: "India",
    hq: "Mumbai",
    segments: ["SCV", "LCV", "MCV", "HCV", "Bus"],
    ev: true,
    color: "#333399",
  },
  {
    id: "ashok-leyland",
    name: "Ashok Leyland",
    country: "India",
    hq: "Chennai",
    segments: ["LCV", "MCV", "HCV", "Bus", "Defence"],
    ev: true,
    color: "#486AAE",
  },
  {
    id: "bharatbenz",
    name: "BharatBenz",
    country: "India",
    hq: "Chennai",
    segments: ["MCV", "HCV"],
    ev: false,
    color: "#4F84C4",
  },
  {
    id: "mahindra",
    name: "Mahindra Truck & Bus",
    country: "India",
    hq: "Mumbai",
    segments: ["SCV", "LCV", "HCV", "Bus"],
    ev: true,
    color: "#12C6B3",
  },
  {
    id: "eicher",
    name: "Eicher (VECV)",
    country: "India",
    hq: "Pithampur",
    segments: ["LCV", "MCV", "HCV", "Bus"],
    ev: true,
    color: "#FF9900",
  },
  {
    id: "volvo",
    name: "Volvo Trucks",
    country: "Sweden",
    hq: "Gothenburg",
    segments: ["HCV"],
    ev: true,
    color: "#001B5B",
  },
  {
    id: "scania",
    name: "Scania",
    country: "Sweden",
    hq: "Södertälje",
    segments: ["HCV", "Bus"],
    ev: true,
    color: "#4F84C4",
  },
  {
    id: "man",
    name: "MAN Truck & Bus",
    country: "Germany",
    hq: "Munich",
    segments: ["MCV", "HCV", "Bus"],
    ev: true,
    color: "#486AAE",
  },
];

export type Vehicle = {
  id: string;
  oemId: string;
  name: string;
  category: "SCV" | "LCV" | "MCV" | "HCV" | "Bus";
  gvw: string;
  payload: string;
  power: string;
  fuel: "Diesel" | "CNG" | "Electric";
  confidence: number;
};

export const VEHICLES: Vehicle[] = [
  {
    id: "prima-3530",
    oemId: "tata",
    name: "Tata Prima 3530.K",
    category: "HCV",
    gvw: "35,000 kg",
    payload: "24,500 kg",
    power: "370 hp",
    fuel: "Diesel",
    confidence: 0.94,
  },
  {
    id: "signa-4825",
    oemId: "tata",
    name: "Tata Signa 4825.TK",
    category: "HCV",
    gvw: "48,000 kg",
    payload: "35,500 kg",
    power: "250 hp",
    fuel: "Diesel",
    confidence: 0.92,
  },
  {
    id: "ace-ev",
    oemId: "tata",
    name: "Tata Ace EV",
    category: "SCV",
    gvw: "1,860 kg",
    payload: "600 kg",
    power: "27 kW",
    fuel: "Electric",
    confidence: 0.96,
  },
  {
    id: "intra-v30",
    oemId: "tata",
    name: "Tata Intra V30",
    category: "SCV",
    gvw: "2,970 kg",
    payload: "1,300 kg",
    power: "70 hp",
    fuel: "Diesel",
    confidence: 0.9,
  },
  {
    id: "boss-1115",
    oemId: "ashok-leyland",
    name: "AL Boss 1115",
    category: "MCV",
    gvw: "11,100 kg",
    payload: "6,400 kg",
    power: "150 hp",
    fuel: "Diesel",
    confidence: 0.88,
  },
  {
    id: "dost-plus",
    oemId: "ashok-leyland",
    name: "AL Dost+",
    category: "LCV",
    gvw: "2,590 kg",
    payload: "1,250 kg",
    power: "80 hp",
    fuel: "Diesel",
    confidence: 0.91,
  },
  {
    id: "bb-1217c",
    oemId: "bharatbenz",
    name: "BharatBenz 1217C",
    category: "MCV",
    gvw: "12,200 kg",
    payload: "7,400 kg",
    power: "170 hp",
    fuel: "Diesel",
    confidence: 0.93,
  },
  {
    id: "bb-4228",
    oemId: "bharatbenz",
    name: "BharatBenz 4228",
    category: "HCV",
    gvw: "42,000 kg",
    payload: "29,000 kg",
    power: "280 hp",
    fuel: "Diesel",
    confidence: 0.9,
  },
];

export const SUGGESTED_PROMPTS = [
  "Compare Tata Prima and BharatBenz trucks",
  "Generate portfolio for Ashok Leyland",
  "Best electric commercial vehicles in India",
  "Compare payload capacities of small commercial vehicles",
];

// Deterministic mock reply generator. No LLM, no network.
export function generateMockReply(prompt: string): string {
  const p = prompt.toLowerCase();

  if (
    p.includes("compare") &&
    p.includes("prima") &&
    p.includes("bharatbenz")
  ) {
    return `## Tata Prima vs BharatBenz — Head-to-Head

| Attribute | Tata Prima 3530.K | BharatBenz 4228 |
|---|---|---|
| Segment | HCV Tipper | HCV Haulage |
| GVW | 35,000 kg | 42,000 kg |
| Payload | 24,500 kg | 29,000 kg |
| Power | 370 hp | 280 hp |
| Fuel | Diesel BS-VI | Diesel BS-VI |
| Confidence | 0.94 | 0.90 |

**Key takeaways**
- Prima leads on **power-to-weight** for tipper duty cycles.
- BharatBenz wins on **long-haul payload economics** and driveline durability.
- Both OEMs offer telematics; Prima ships **Fleet Edge** as standard.

*Sources: OEM spec sheets, ARAI type-approval filings, published dealer brochures.*`;
  }

  if (p.includes("portfolio") && p.includes("ashok")) {
    return `## Ashok Leyland — Portfolio Snapshot

**Segments covered:** LCV, MCV, HCV, Bus, Defence

### Highlighted models
1. **AL Dost+** — LCV, 2,590 kg GVW, 1,250 kg payload
2. **AL Boss 1115** — MCV, 11,100 kg GVW, 150 hp
3. **AL 4825 Captain** — HCV tractor, 48 T GCW
4. **AL Switch EiV 12** — 12 m electric bus

### Strategic notes
- Strong presence in **South & East India** haulage
- **Switch Mobility** driving EV bus & LCV push
- Defence portfolio (Stallion 4x4) provides counter-cyclical revenue

*Report generated from the mock knowledge graph.*`;
  }

  if (p.includes("electric") || p.includes(" ev ") || p.endsWith(" ev")) {
    return `## Leading Electric Commercial Vehicles in India

- **Tata Ace EV** — last-mile SCV, 600 kg payload, 154 km range
- **Mahindra Treo Zor** — 3-wheeler cargo, 550 kg payload
- **Switch EiV 12** — 12 m city bus, 300 km range
- **Eicher Pro 2055 EV** — LCV, 5.5 T GVW, 100 kWh pack
- **Olectra K9** — intercity electric bus, 250 km range

**Adoption drivers:** FAME-II incentives, city-level LEZ mandates, TCO parity for urban duty cycles under 150 km/day.`;
  }

  if (p.includes("payload") && p.includes("scv")) {
    return `## SCV Payload Comparison

| Model | Payload | GVW | Fuel |
|---|---|---|---|
| Tata Ace EV | 600 kg | 1,860 kg | Electric |
| Tata Intra V30 | 1,300 kg | 2,970 kg | Diesel |
| AL Dost+ | 1,250 kg | 2,590 kg | Diesel |
| Mahindra Jeeto | 700 kg | 1,470 kg | Diesel |

Intra V30 leads on absolute payload; Ace EV leads on operating-cost per km in urban duty cycles.`;
  }

  return `Here is what I found for **"${prompt}"**.

- The multi-agent research pipeline classified this as a **general portfolio question**.
- Retrieved 6 candidate sources from the vector store (FAISS) with an average relevance of 0.82.
- Cross-referenced 4 nodes in the Neo4j knowledge graph.

### Summary
Commercial vehicle intelligence for this query indicates activity across Tata Motors, Ashok Leyland and BharatBenz. Ask a more specific question (e.g. *"Compare payload of Tata Signa vs BharatBenz 4228"*) to trigger a deeper report with a downloadable DOCX.

*Note: this response is generated from the local mock database while the FastAPI backend is disconnected.*`;
}
