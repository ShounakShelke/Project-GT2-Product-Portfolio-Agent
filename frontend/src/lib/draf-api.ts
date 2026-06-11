import type { AgentReport } from "@/components/draf/ReportView";
import type { LogLine } from "@/components/draf/AgentTerminal";

export type DrafStreamEvent =
  | { type: "log"; payload: LogLine }
  | { type: "step"; payload: { activeStep: number } }
  | { type: "report"; payload: AgentReport }
  | { type: "error"; payload: { message: string } };

export interface PortfolioVehicle {
  manufacturer: string;
  name: string;
  category: string;
  application: string;
  price: string;
  payload: string;
  gvw: string;
  passengers: string;
  range: string;
  image: {
    url: string;
    status: string;
    sourceLabel?: string;
    confidence?: number;
  };
  trust: {
    score: number;
    label: string;
    reason: string;
  };
}

export interface PortfolioCategoryGroup {
  category: string;
  vehicles: PortfolioVehicle[];
}

export interface PortfolioPreview {
  oem: string;
  generatedAt: string;
  categories: PortfolioCategoryGroup[];
  upcomingModels: {
    name: string;
    vehicle_type: string;
    expected_launch: string;
    description: string;
    source_url?: string;
    confidence: number;
  }[];
  fleetImplications: string;
  procurementImplications: string;
  operationalImplications: string;
  businessImpact: string;
}

const API_BASE = import.meta.env.VITE_DRAF_API_URL ?? "http://127.0.0.1:8000";

export async function streamResearchQuery(
  query: string,
  onEvent: (event: DrafStreamEvent) => void,
): Promise<void> {
  const response = await fetch(`${API_BASE}/query/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  if (!response.ok || !response.body) {
    throw new Error(`Backend request failed with status ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) {
      if (!line.trim()) continue;
      onEvent(JSON.parse(line) as DrafStreamEvent);
    }
  }

  if (buffer.trim()) {
    onEvent(JSON.parse(buffer) as DrafStreamEvent);
  }
}

export async function generatePortfolioDocx(oem: string, columns: string[]): Promise<Blob> {
  const response = await fetch(`${API_BASE}/portfolio/docx`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ oem, columns }),
  });

  if (!response.ok) {
    throw new Error(`Portfolio document failed with status ${response.status}`);
  }

  return response.blob();
}

export async function generatePortfolioPreview(oem: string, columns: string[]): Promise<PortfolioPreview> {
  const response = await fetch(`${API_BASE}/portfolio/preview`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ oem, columns }),
  });

  if (!response.ok) {
    throw new Error(`Portfolio preview failed with status ${response.status}`);
  }

  return response.json();
}
