import type { AgentReport } from "./ReportView";

export interface MockScenario {
  query: string;
  steps: { msg: string; kind?: "info" | "ok" | "warn"; delay: number }[];
  report: AgentReport;
}

const compareScenario: MockScenario = {
  query: "Compare Volvo FM Electric and Scania 45R Electric",
  steps: [
    { msg: "Parsing query intent: COMPARE - entities=[Volvo FM Electric, Scania 45R Electric]", delay: 600 },
    { msg: "Planning research: 2 OEMs, 4 source classes, 9 facts", delay: 700 },
    { msg: "Discovering sources via OEM index and search API...", delay: 800 },
    { msg: "Source found: volvotrucks.com/products/fm-electric", kind: "ok", delay: 700 },
    { msg: "Source found: scania.com/products/trucks/battery-electric", kind: "ok", delay: 700 },
    { msg: "Fetching product pages with headless rendering...", delay: 800 },
    { msg: "Reading PDF: Volvo_FM_Electric_Specsheet.pdf", delay: 800 },
    { msg: "Reading PDF: Scania_45R_BEV_Brochure.pdf", delay: 800 },
    { msg: "Extracting battery, charging, range, and GVW fields...", delay: 800 },
    { msg: "Cross-verifying 14 facts across 5 sources", delay: 800 },
    { msg: "All critical facts confirmed by at least 2 official sources", kind: "ok", delay: 700 },
    { msg: "Persisting structured facts to product knowledge store", delay: 700 },
    { msg: "Generating comparison report...", delay: 700 },
    { msg: "Trust score computed: 94%", kind: "ok", delay: 600 },
    { msg: "Research complete.", kind: "ok", delay: 400 },
  ],
  report: {
    query: "Compare Volvo FM Electric and Scania 45R Electric",
    executiveSummary:
      "Volvo FM Electric provides strong urban and regional hauling capabilities with a mature European service network, while Scania 45R Electric prioritises higher onboard energy and faster charging for long-distance operational flexibility. Both trucks target regional distribution but differ materially in battery sizing, charging power, and powertrain configuration.",
    keyFindings: [
      { label: "Battery Capacity", a: "Volvo: 540 kWh", b: "Scania: 624 kWh" },
      { label: "DC Charging", a: "Volvo: 250 kW", b: "Scania: 375 kW" },
      { label: "Range (laden)", a: "Volvo: about 300 km", b: "Scania: about 350 km" },
      { label: "GVW Range", a: "Volvo: up to 44 t", b: "Scania: up to 64 t" },
      { label: "Powertrain", a: "Volvo: 3 e-motors, 666 kW", b: "Scania: 2 e-motors, 560 kW" },
    ],
    comparisonHeaders: ["Volvo FM Electric", "Scania 45R Electric"],
    specs: [
      { label: "Battery Capacity", a: "540 kWh", b: "624 kWh" },
      { label: "Continuous Power", a: "330 kW", b: "400 kW" },
      { label: "Peak Power", a: "666 kW", b: "560 kW" },
      { label: "DC Charging", a: "250 kW", b: "375 kW" },
      { label: "Range (laden)", a: "about 300 km", b: "about 350 km" },
      { label: "Max GVW", a: "44 t", b: "64 t" },
      { label: "Cabin", a: "FM Sleeper / Day", b: "R-series CR20" },
      { label: "Markets", a: "EU, UK, ANZ", b: "EU, UK, LATAM" },
    ],
    advantages: [
      {
        entity: "Volvo FM Electric",
        points: [
          "Mature dealer and service network across Europe",
          "Triple e-motor layout offers higher peak torque",
          "Proven uptime in regional distribution duty cycles",
        ],
      },
      {
        entity: "Scania 45R Electric",
        points: [
          "Higher usable battery energy at 624 kWh",
          "375 kW charging reduces opportunity-charge time",
          "Higher GVW envelope suits heavy-haul applications",
        ],
      },
    ],
    disadvantages: [
      {
        entity: "Volvo FM Electric",
        points: ["Lower charging power than the competitor", "Smaller battery limits long-haul range"],
      },
      {
        entity: "Scania 45R Electric",
        points: ["Heavier curb weight can reduce payload", "Service network is thinner in some regions"],
      },
    ],
    recommendation:
      "For predictable regional distribution with established service infrastructure, choose Volvo FM Electric. For operators requiring longer per-cycle range, heavier GVW, and faster opportunity charging, Scania 45R Electric is the stronger choice.",
    sources: [
      {
        title: "volvotrucks.com - FM Electric product page",
        url: "https://www.volvotrucks.com/en-en/trucks/trucks/volvo-fm/volvo-fm-electric.html",
        official: true,
        type: "Web",
        confidence: 98,
        accessedAt: "2026-06-04",
        snippet: "Volvo FM Electric delivers up to 666 kW peak power with a 540 kWh battery for regional haul.",
      },
      {
        title: "Volvo FM Electric specification sheet",
        url: "https://www.volvotrucks.com/content/dam/volvo-trucks/fm-electric-specs.pdf",
        official: true,
        type: "PDF",
        confidence: 96,
        accessedAt: "2026-06-04",
        snippet: "DC fast charging up to 250 kW, GVW up to 44 t, triple e-motor drivetrain.",
      },
      {
        title: "scania.com - Battery Electric Trucks",
        url: "https://www.scania.com/global/en/home/products/trucks/battery-electric.html",
        official: true,
        type: "Web",
        confidence: 97,
        accessedAt: "2026-06-04",
        snippet: "Scania 45R BEV introduces 624 kWh onboard energy and 375 kW DC charging.",
      },
      {
        title: "Scania 45R BEV brochure",
        url: "https://www.scania.com/content/dam/scania/electric/45r-brochure.pdf",
        official: true,
        type: "PDF",
        confidence: 95,
        accessedAt: "2026-06-04",
      },
      {
        title: "ICCT - EU heavy-duty BEV market brief 2024",
        url: "https://theicct.org/publication/eu-hdv-bev-market-2024/",
        official: false,
        type: "Web",
        confidence: 82,
        accessedAt: "2026-06-04",
        snippet: "Regional distribution segment shows the fastest BEV truck adoption across EU-27.",
      },
    ],
    trust: { score: 94, evidenceCount: 14, officialSources: 12, crossVerification: "Passed" },
  },
};

const signaScenario: MockScenario = {
  query: "Tell me everything about Tata Signa 5530.S",
  steps: [
    { msg: "Parsing query intent: PROFILE - entity=Tata Signa 5530.S", delay: 600 },
    { msg: "Planning research: 1 OEM, dealer pages, and brochure PDF", delay: 700 },
    { msg: "Source found: tatamotors.com - Signa 5530.S", kind: "ok", delay: 700 },
    { msg: "Reading PDF: Signa_5530S_Brochure.pdf", delay: 800 },
    { msg: "Extracting GVW, engine, gearbox, and axle configuration...", delay: 800 },
    { msg: "Cross-verifying with authorised dealer microsites...", delay: 700 },
    { msg: "Trust score computed: 88%", kind: "warn", delay: 500 },
    { msg: "Research complete.", kind: "ok", delay: 400 },
  ],
  report: {
    query: "Tell me everything about Tata Signa 5530.S",
    executiveSummary:
      "The Tata Signa 5530.S is a 55-tonne GCW tractor head built for high-tonnage long-haul applications across Indian highway corridors, powered by the Cummins ISBe 5.9L engine paired with a 9-speed manual gearbox.",
    keyFindings: [
      { label: "Configuration", a: "4x2 prime mover tractor" },
      { label: "Engine", a: "Cummins ISBe 5.9L, 280 hp" },
      { label: "Torque", a: "1100 Nm at 1200-1700 rpm" },
      { label: "GCW", a: "55,000 kg" },
      { label: "Gearbox", a: "9-speed manual G-901" },
    ],
    specs: [
      { label: "Engine", a: "Cummins ISBe 5.9L" },
      { label: "Max Power", a: "280 hp at 2500 rpm" },
      { label: "Max Torque", a: "1100 Nm" },
      { label: "Gearbox", a: "G-901 9-speed manual" },
      { label: "Front Axle", a: "7,500 kg" },
      { label: "Rear Axle", a: "21,000 kg tandem" },
      { label: "Fuel Tank", a: "365 L" },
      { label: "Cabin", a: "Day cab, AC optional" },
    ],
    advantages: [
      {
        entity: "Tata Signa 5530.S",
        points: [
          "Wide service footprint across India",
          "Proven Cummins driveline",
          "Competitive TCO for fleet operators",
        ],
      },
    ],
    disadvantages: [
      {
        entity: "Tata Signa 5530.S",
        points: ["Manual-only gearbox at this trim", "Day cab limits long-haul rest comfort"],
      },
    ],
    recommendation:
      "A reliable mainstream tractor choice for high-tonnage Indian fleets prioritising service reach and predictable running cost. Consider higher-spec Prima variants if AMT or sleeper cab is required.",
    sources: [
      { title: "tatamotors.com - Signa 5530.S", url: "https://www.tatamotors.com/", official: true },
      { title: "Signa 5530.S brochure", url: "https://www.tatamotors.com/", official: true, type: "PDF" },
      { title: "Authorised dealer microsite spec page", url: "https://www.tatamotors.com/", official: true },
    ],
    trust: { score: 88, evidenceCount: 9, officialSources: 7, crossVerification: "Partial" },
  },
};

const ashokLeylandScenario: MockScenario = {
  query: "Show all electric trucks offered by Ashok Leyland",
  steps: [
    { msg: "Parsing query intent: CATALOG - brand=Ashok Leyland - filter=BEV", delay: 600 },
    { msg: "Discovering OEM index and Switch Mobility catalogue...", delay: 800 },
    { msg: "Source found: ashokleyland.com and switchmobility.com", kind: "ok", delay: 700 },
    { msg: "Limited press coverage for 2 SKUs", kind: "warn", delay: 700 },
    { msg: "Trust score computed: 71%", kind: "warn", delay: 500 },
    { msg: "Research complete.", kind: "ok", delay: 400 },
  ],
  report: {
    query: "Show all electric trucks offered by Ashok Leyland",
    executiveSummary:
      "Ashok Leyland's electric commercial vehicle portfolio is delivered through its EV subsidiary Switch Mobility, spanning light, intermediate, and heavy-duty BEV trucks targeted at intra-city distribution and last-mile logistics.",
    keyFindings: [
      { label: "Boss EV", a: "ICV BEV, about 14 t GVW" },
      { label: "AVTR EV", a: "Modular platform, 18-55 t" },
      { label: "Dost EV", a: "LCV BEV through Switch IeV" },
      { label: "Partner EV", a: "ICV last-mile" },
    ],
    specs: [
      { label: "Boss EV Battery", a: "about 150 kWh" },
      { label: "Boss EV Range", a: "about 150 km" },
      { label: "AVTR EV Platform", a: "Modular 4x2 / 6x4" },
      { label: "Dost EV Payload", a: "about 1.0 t" },
      { label: "Partner EV Battery", a: "about 75 kWh" },
    ],
    advantages: [
      {
        entity: "Ashok Leyland / Switch",
        points: [
          "Strong domestic service footprint",
          "Modular AVTR EV platform scales to heavy GVW",
          "Backed by Hinduja group EV roadmap",
        ],
      },
    ],
    disadvantages: [
      {
        entity: "Ashok Leyland / Switch",
        points: ["Public spec sheets are sparse for some SKUs", "Charging infrastructure is still maturing for HCV BEV"],
      },
    ],
    recommendation:
      "Operators evaluating Indian-market BEV trucks should shortlist Boss EV and AVTR EV for ICV/HCV duty cycles. Validate spec sheets directly with Switch Mobility before commercial commitment.",
    sources: [
      { title: "ashokleyland.com - electric range", url: "https://www.ashokleyland.com/", official: true },
      { title: "switchmobility.com - truck portfolio", url: "https://www.switchmobility.com/", official: true },
      { title: "Industry press release Q4 2024", url: "https://www.switchmobility.com/", official: false },
    ],
    trust: { score: 71, evidenceCount: 6, officialSources: 4, crossVerification: "Partial" },
  },
};

export const SCENARIOS: MockScenario[] = [compareScenario, signaScenario, ashokLeylandScenario];

export function findScenario(query: string): MockScenario {
  const q = query.toLowerCase();
  if (q.includes("ashok") || q.includes("leyland")) return ashokLeylandScenario;
  if (q.includes("signa") || q.includes("tata")) return signaScenario;
  return compareScenario;
}
