import { z } from "zod";

export const API_BASE =
  import.meta.env.VITE_DRAF_API_URL ?? "http://127.0.0.1:8000";

const sourceRefSchema = z
  .object({
    title: z.string().default("Source"),
    url: z.string().default(""),
    official: z.boolean().default(false),
    snippet: z.string().nullish(),
    publishedAt: z.string().nullish(),
    lastUpdatedAt: z.string().nullish(),
    accessedAt: z.string().nullish(),
    type: z.string().optional(),
    evidenceCount: z.number().default(0),
  })
  .passthrough();

const retrievalDiagnosticsSchema = z
  .object({
    structuredResultsFound: z.number().default(0),
    exactResultsFound: z.number().default(0),
    vectorResultsFound: z.number().default(0),
    graphResultsFound: z.number().default(0),
    sourceCount: z.number().default(0),
    productCount: z.number().default(0),
  })
  .passthrough();

const procurementAssessmentSchema = z
  .object({
    entity: z.string().default(""),
    operationalFitScore: z.number().default(0),
    commercialFitScore: z.number().default(0),
    scalabilityScore: z.number().default(0),
    riskScore: z.number().default(0),
    notes: z.array(z.string()).default([]),
  })
  .passthrough();

const decisionSummarySchema = z
  .object({
    entity: z.string().default(""),
    recommendation: z.string().default(""),
    decisionScore: z.number().default(0),
    trustScore: z.number().default(0),
    rationale: z.string().default(""),
    blockers: z.array(z.string()).default([]),
  })
  .passthrough();

export const agentReportSchema = z
  .object({
    query: z.string().default(""),
    answer: z.string().default(""),
    executiveSummary: z.string().default(""),
    keyFindings: z.array(z.record(z.string())).default([]),
    specs: z.array(z.record(z.string())).default([]),
    comparisonHeaders: z.tuple([z.string(), z.string()]).nullish(),
    advantages: z
      .array(
        z
          .object({
            entity: z.string().default(""),
            points: z.array(z.string()).default([]),
          })
          .passthrough(),
      )
      .default([]),
    disadvantages: z
      .array(
        z
          .object({
            entity: z.string().default(""),
            points: z.array(z.string()).default([]),
          })
          .passthrough(),
      )
      .default([]),
    recommendation: z.string().default(""),
    sources: z.array(sourceRefSchema).default([]),
    oemCoverage: z.array(z.record(z.unknown())).default([]),
    retrievalDiagnostics: retrievalDiagnosticsSchema.default({}),
    researchId: z.string().optional(),
    procurementAnalysis: z.array(procurementAssessmentSchema).default([]),
    trustScore: z.number().default(0),
    decisionSummary: z.array(decisionSummarySchema).default([]),
      metrics: z
        .object({
          llmTokens: z.number().default(0),
          searchTokens: z.number().default(0),
          graphTokens: z.number().default(0),
          retrievalTokens: z.number().default(0),
          latencyMs: z.number().default(0),
          systemInputTokens: z.number().default(0),
          userInputTokens: z.number().default(0),
          retrievalInputTokens: z.number().default(0),
          kgInputTokens: z.number().default(0),
          toolOutputTokens: z.number().default(0),
          outputTokens: z.number().default(0),
          totalTokens: z.number().default(0),
          estimatedCostUsd: z.number().default(0),
          // WebSearch API metrics
          websearchApiCalls: z.number().default(0),
          websearchPagesScraped: z.number().default(0),
          websearchWebsitesVisited: z.number().default(0),
          websearchProvider: z.string().default(""),
          websearchEstimatedCostUsd: z.number().default(0),
        })
        .optional(),
  })
  .passthrough();

const imageEvidenceSchema = z
  .object({
    url: z.string().default(""),
    status: z.string().default("unavailable"),
    source_tier: z.number().default(0),
    source_label: z.string().default("No image evidence"),
    sourceLabel: z.string().optional(),
    confidence: z.number().default(0),
    reason: z.string().default(""),
  })
  .passthrough();

const fieldProvenanceSchema = z
  .object({
    field: z.string().default(""),
    value: z.string().default(""),
    source_url: z.string().default(""),
    source_tier: z.number().default(0),
    source_label: z.string().default("No evidence"),
    confidence: z.number().default(0),
    recovery_method: z.string().default("unavailable"),
    evidence: z.string().default(""),
  })
  .passthrough();

const trustScoreSchema = z
  .object({
    score: z.number().default(0),
    label: z.string().default("No evidence"),
    tiers: z.array(z.number()).default([]),
    reason: z.string().default(""),
  })
  .passthrough();

const portfolioVehicleSchema = z
  .object({
    manufacturer: z.string().default(""),
    name: z.string().default(""),
    category: z.string().default("Other"),
    application: z.string().default(""),
    price: z.string().default(""),
    payload: z.string().default(""),
    gvw: z.string().default(""),
    passengers: z.string().default(""),
    range: z.string().default(""),
    image: imageEvidenceSchema.default({}),
    fields: z.record(fieldProvenanceSchema).default({}),
    trust: trustScoreSchema,
    source_url: z.string().default(""),
    engine: z.string().default(""),
    power: z.string().default(""),
    torque: z.string().default(""),
    transmission: z.string().default(""),
    fuel_tank: z.string().default(""),
    battery: z.string().default(""),
    charging: z.string().default(""),
    wheelbase: z.string().default(""),
    cabin: z.string().default(""),
    direct_competitors: z.array(z.string()).default([]),
    advantages: z.array(z.string()).default([]),
    disadvantages: z.array(z.string()).default([]),
  })
  .passthrough();

export const portfolioPreviewSchema = z
  .object({
    oem: z.string().default(""),
    generatedAt: z.string().default(""),
    categories: z
      .array(
        z
          .object({
            category: z.string().default("Other"),
            vehicles: z.array(portfolioVehicleSchema).default([]),
          })
          .passthrough(),
      )
      .default([]),
    upcomingModels: z
      .array(
        z
          .object({
            name: z.string().default(""),
            vehicle_type: z.string().default("Commercial vehicle roadmap"),
            powertrain: z.string().default(""),
            expected_launch: z.string().default("Not publicly confirmed"),
            description: z.string().default(""),
            source_url: z.string().default(""),
            confidence: z.number().default(0),
          })
          .passthrough(),
      )
      .default([]),
    sources: z.array(sourceRefSchema).default([]),
    fleetImplications: z.string().default(""),
    procurementImplications: z.string().default(""),
    operationalImplications: z.string().default(""),
    businessImpact: z.string().default(""),
    diagnostics: z.record(z.unknown()).default({}),
    procurementAssessments: z.array(procurementAssessmentSchema).default([]),
    sourceShortfall: z.number().default(0),
    lastSourceUpdate: z.string().nullish(),
  })
  .passthrough();

export type AgentReport = z.infer<typeof agentReportSchema>;
export type PortfolioPreview = z.infer<typeof portfolioPreviewSchema>;
export type PortfolioVehicle =
  PortfolioPreview["categories"][number]["vehicles"][number];
export type ProcurementAssessment = z.infer<typeof procurementAssessmentSchema>;

export type StreamEvent =
  | {
      type: "log";
      payload: {
        ts?: string;
        msg?: string;
        message?: string;
        kind?: string;
        channel?: string;
        level?: string;
        source?: string;
      };
    }
  | { type: "step"; payload: { activeStep?: number; label?: string } }
  | { type: "report"; payload: AgentReport }
  | { type: "error"; payload: { message: string } };

export type TestingDocxPayload = {
  conversation: unknown[];
  reports: unknown[];
  metadata: Record<string, unknown>;
  timestamps: { startedAt: string; completedAt: string };
};

export type GraphHealth = {
  status?: string;
  connected: boolean;
  database?: string;
  nodeCount?: number;
  relationshipCount?: number;
  error?: string;
};

async function request(path: string, init?: RequestInit) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
      ...init?.headers,
    },
  });

  if (!response.ok) {
    const body = await response.text().catch(() => "");
    throw new Error(
      `${path} failed with status ${response.status}${body ? `: ${body.slice(0, 180)}` : ""}`,
    );
  }

  return response;
}

export async function getHealth() {
  return (await request("/health")).json() as Promise<Record<string, unknown>>;
}

export async function getManufacturers() {
  return (await request("/manufacturers")).json() as Promise<
    Array<{ name: string; domains?: string[]; [key: string]: unknown }>
  >;
}

export async function getObservability() {
  return (await request("/admin/observability")).json() as Promise<
    Record<string, number>
  >;
}

export async function getOemCoverage() {
  return (await request("/admin/oem-coverage")).json() as Promise<
    Array<Record<string, unknown>>
  >;
}

export async function getDiscoveryStatus() {
  return (await request("/admin/discovery-status")).json() as Promise<
    Record<string, unknown>
  >;
}

export async function getDiscoveryPlan() {
  return (await request("/admin/discovery-plan")).json() as Promise<
    Array<Record<string, unknown>>
  >;
}

export async function getIngestionSchedule() {
  return (await request("/admin/ingestion-schedule")).json() as Promise<
    Array<Record<string, unknown>>
  >;
}

export async function getIngestionJobs() {
  return (await request("/admin/ingestion-jobs")).json() as Promise<
    Array<Record<string, unknown>>
  >;
}

export async function runIngestion(oem?: string) {
  const suffix = oem ? `?oem=${encodeURIComponent(oem)}` : "";
  return (
    await request(`/admin/run-ingestion${suffix}`, { method: "POST" })
  ).json() as Promise<Array<Record<string, unknown>>>;
}

export async function getReviewQueue() {
  return (await request("/admin/review-queue")).json() as Promise<
    Array<Record<string, unknown>>
  >;
}

export async function getRetrievalDiagnostics(query: string) {
  return (
    await request(
      `/admin/retrieval-diagnostics?query=${encodeURIComponent(query)}`,
    )
  ).json() as Promise<Record<string, unknown>>;
}

export async function queryResearch(query: string) {
  const payload = await (
    await request("/query", { method: "POST", body: JSON.stringify({ query }) })
  ).json();
  return agentReportSchema.parse(payload);
}

export async function streamResearchQuery(
  query: string,
  onEvent: (event: StreamEvent) => void,
  options?: { model_version?: string; max_thinking?: boolean },
) {
  const response = await request("/query/stream", {
    method: "POST",
    body: JSON.stringify({
      query,
      model_version: options?.model_version,
      max_thinking: options?.max_thinking ?? false,
    }),
  });
  if (!response.body)
    throw new Error("Streaming response did not include a body");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) emitStreamLine(line, onEvent);
  }

  if (buffer.trim()) emitStreamLine(buffer, onEvent);
}

function emitStreamLine(line: string, onEvent: (event: StreamEvent) => void) {
  if (!line.trim()) return;
  const raw = JSON.parse(line);
  if (raw.type === "report") {
    try {
      onEvent({ type: "report", payload: agentReportSchema.parse(raw.payload) });
    } catch (err) {
      console.error("Zod Schema parsing failed for report payload:", err, raw.payload);
      onEvent({ type: "error", payload: { message: `Report schema validation failed: ${err instanceof Error ? err.message : String(err)}` } });
    }
    return;
  }
  onEvent(raw as StreamEvent);
}

export async function generatePortfolioPreview(
  oem: string,
  columns = fixedPortfolioColumns,
) {
  const payload = await (
    await request("/portfolio/preview", {
      method: "POST",
      body: JSON.stringify({ oem, columns }),
    })
  ).json();
  return portfolioPreviewSchema.parse(payload);
}

export async function generatePortfolioDocx(
  oem: string,
  columns = fixedPortfolioColumns,
) {
  return (
    await request("/portfolio/docx", {
      method: "POST",
      body: JSON.stringify({ oem, columns }),
    })
  ).blob();
}

export async function generateTestingDocx(payload: TestingDocxPayload) {
  return (
    await request("/admin/testing-docx", {
      method: "POST",
      body: JSON.stringify(payload),
    })
  ).blob();
}

export async function getGraphHealth(): Promise<GraphHealth> {
  return (await request("/graph/health")).json() as Promise<GraphHealth>;
}

export async function getGraphPresets() {
  return (await request("/graph/cypher-presets")).json() as Promise<
    Array<{ label: string; query: string }>
  >;
}

export async function getGraphSummary() {
  return (await request("/graph/summary")).json() as Promise<
    Record<string, unknown>
  >;
}

export async function runCypherQuery(
  query: string,
  params: Record<string, unknown> = {},
) {
  return (
    await request("/graph/cypher", {
      method: "POST",
      body: JSON.stringify({ query, params }),
    })
  ).json() as Promise<Array<Record<string, unknown>>>;
}

export async function searchGraph(q: string, limit = 20) {
  return (
    await request(`/graph/search?q=${encodeURIComponent(q)}&limit=${limit}`)
  ).json() as Promise<Array<Record<string, unknown>>>;
}

export async function getGraphNeighborhood(
  entity: string,
  depth = 2,
  limit = 50,
) {
  return (
    await request(
      `/graph/neighborhood?entity=${encodeURIComponent(entity)}&depth=${depth}&limit=${limit}`,
    )
  ).json() as Promise<Array<Record<string, unknown>>>;
}

export const fixedPortfolioColumns = [
  "Image",
  "Name",
  "Application",
  "Price",
  "Payload",
  "GVW",
  "Passengers",
  "Range",
];

export function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export function downloadText(content: string, filename: string) {
  downloadBlob(
    new Blob([content], { type: "text/markdown;charset=utf-8" }),
    filename,
  );
}
