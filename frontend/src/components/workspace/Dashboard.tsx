import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Activity, BarChart3, Bot, Brain, Database, FileText, GitBranch, Layers, MessageCircle, RefreshCw, ShieldCheck, Truck } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip as ChartTooltip, XAxis, YAxis } from "recharts";
import { Button } from "@/components/ui/button";
import { useWorkspace } from "@/lib/workspace-context";
import {
  getDiscoveryPlan,
  getDiscoveryStatus,
  getHealth,
  getIngestionJobs,
  getIngestionSchedule,
  getObservability,
  getOemCoverage,
  getReviewQueue,
} from "@/lib/product-portfolio-api";
import functionalArchitecture from "@/assets/architecture/functional-architecture.png";
import technicalArchitectureOne from "@/assets/architecture/technical-architecture-1.png";
import technicalArchitectureTwo from "@/assets/architecture/technical-architecture-2.png";

const architectureCards = [
  {
    title: "Functional Architecture",
    image: functionalArchitecture,
    caption: "Business-facing Product Portfolio Agent workflow.",
    explanation: "Shows user entry points, central knowledge base, orchestrator responsibilities, intelligence agents, and output layers.",
    components: "Chat, Portfolio Generator, Dashboard, Product Registry, SQLite, Knowledge Graph, Vector Search, Reports Cache.",
    interaction: "User requests move through the orchestrator, retrieve trusted facts, and return chat answers or portfolio reports.",
  },
  {
    title: "Technical Architecture",
    image: technicalArchitectureOne,
    caption: "Layered backend and frontend system architecture.",
    explanation: "Maps live user query flow and background ingestion flow across query intelligence, discovery, extraction, validation, retrieval, AI, and output layers.",
    components: "Query Router, Planner Agent, Research Agent, Tavily, Firecrawl, validators, vector database, graph database, object storage.",
    interaction: "Live queries and ingestion jobs share the registry so chatbot answers and DOCX portfolios stay aligned.",
  },
  {
    title: "Runtime Intelligence Map",
    image: technicalArchitectureTwo,
    caption: "Detailed technical flow for source ingestion and retrieval.",
    explanation: "Highlights source tiers, recovery agents, hybrid retrieval, decision logic, anomaly detection, and critical combination.",
    components: "Source intelligence, readers, recovery orchestrator, data quality guard, hybrid retrieval agent, decision logic agent.",
    interaction: "Validated products and facts are persisted, scored, retrieved, and synthesized into operational recommendations.",
  },
];

const infoCards = [
  { icon: GitBranch, title: "Overall DRAF Workflow", text: "Classifies intent, plans research, discovers sources, extracts facts, validates evidence, retrieves context, and synthesizes answers." },
  { icon: Bot, title: "Multi-agent Orchestration", text: "Specialized agents handle routing, planning, discovery, recovery, validation, procurement analysis, and decision synthesis." },
  { icon: Database, title: "Backend Services", text: "FastAPI endpoints expose health, streaming chat, portfolio preview/DOCX, observability, ingestion, and review control planes." },
  { icon: Layers, title: "Retrieval Pipeline", text: "Structured registry results are prioritized before graph context and vector semantic matches." },
  { icon: Brain, title: "Knowledge Graph Interaction", text: "OEM, vehicle, application, powertrain, competitor, and source relationships enrich retrieval and comparison." },
  { icon: FileText, title: "Portfolio Generation", text: "Registry-first portfolio reports group vehicle rows by category and preserve backend field semantics." },
  { icon: ShieldCheck, title: "Procurement Analysis", text: "Operational fit, commercial fit, scalability, risk, trust score, and penalties guide shortlisting." },
  { icon: BarChart3, title: "Decision Synthesis", text: "Evidence quality and blockers are converted into concise recommendations with auditable context." },
];

export function Dashboard() {
  const ws = useWorkspace();
  const health = useQuery({ queryKey: ["health"], queryFn: getHealth });
  const observability = useQuery({ queryKey: ["observability"], queryFn: getObservability });
  const coverage = useQuery({ queryKey: ["oem-coverage"], queryFn: getOemCoverage });
  const discovery = useQuery({ queryKey: ["discovery-status"], queryFn: getDiscoveryStatus });
  const discoveryPlan = useQuery({ queryKey: ["discovery-plan"], queryFn: getDiscoveryPlan });
  const schedule = useQuery({ queryKey: ["ingestion-schedule"], queryFn: getIngestionSchedule });
  const jobs = useQuery({ queryKey: ["ingestion-jobs"], queryFn: getIngestionJobs });
  const reviews = useQuery({ queryKey: ["review-queue"], queryFn: getReviewQueue });

  const metrics = normalizeMetrics(observability.data);
  const coverageRows = coverage.data ?? [];
  const coverageChart = coverageRows.slice(0, 10).map((row) => ({
    name: String(row.oem ?? row.registryName ?? "OEM").replace(" Commercial Vehicles", ""),
    coverage: Number(row.coveragePercent ?? row.coverage ?? 0),
    facts: Number(row.factsExtracted ?? 0),
  }));
  const supportChart = useMemo(() => {
    const counts = new Map<string, number>();
    for (const row of coverageRows) {
      const label = String(row.supportLabel ?? "Unknown");
      counts.set(label, (counts.get(label) ?? 0) + 1);
    }
    return [...counts.entries()].map(([name, value]) => ({ name, value }));
  }, [coverageRows]);

  return (
    <main className="mx-auto max-w-7xl px-5 pb-16 pt-24">
      <section className="min-h-[52vh] rounded-[8px] border border-border/70 bg-white/54 px-6 py-8 shadow-[var(--shadow-soft)] md:px-10 md:py-12">
        <div className="grid gap-8 lg:grid-cols-[1.08fr_0.92fr] lg:items-end">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full border border-border/70 bg-white/70 px-3 py-1 text-xs font-semibold uppercase text-muted-foreground">
              <Activity className="h-3.5 w-3.5 text-emerald-700" />
              {health.data?.status === "ok" ? "Backend online" : health.isLoading ? "Checking backend" : "Backend status unavailable"}
            </div>
            <h1 className="mt-5 max-w-3xl text-5xl font-semibold leading-tight md:text-6xl">
              Product Portfolio Agent
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-7 text-muted-foreground">
              Premium commercial vehicle portfolio intelligence with live research, source confidence, observability, and DOCX catalogue generation.
            </p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Button onClick={() => ws.togglePanel("chat")} className="rounded-lg">
                <MessageCircle className="mr-2 h-4 w-4" />
                Open Chat
              </Button>
              <Button onClick={() => ws.togglePanel("portfolio")} variant="outline" className="rounded-lg bg-white/60">
                <Truck className="mr-2 h-4 w-4" />
                Generate Portfolio
              </Button>
              <Button onClick={() => ws.setLogVisible(true)} variant="outline" className="rounded-lg bg-white/60">
                <Activity className="mr-2 h-4 w-4" />
                View Logs
              </Button>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <MetricCard label="Registry Records" value={metrics.registry} icon={Database} />
            <MetricCard label="Facts" value={metrics.facts} icon={Layers} />
            <MetricCard label="Conflicts" value={metrics.conflicts} icon={GitBranch} />
            <MetricCard label="Reviews" value={reviews.data?.length ?? metrics.reviews} icon={ShieldCheck} />
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-4 lg:grid-cols-[1.1fr_0.9fr]">
        <Panel title="OEM Coverage" subtitle={`${coverageRows.length || 0} configured OEMs`}>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={coverageChart}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis dataKey="name" tick={{ fontSize: 10 }} interval={0} angle={-20} textAnchor="end" height={70} />
                <YAxis tick={{ fontSize: 11 }} />
                <ChartTooltip />
                <Bar dataKey="coverage" fill="#1f2937" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Panel>
        <Panel title="Support Levels" subtitle="Current evidence readiness">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={supportChart} dataKey="value" nameKey="name" innerRadius={56} outerRadius={96} paddingAngle={3}>
                  {supportChart.map((_, index) => <Cell key={index} fill={["#1f2937", "#0f766e", "#b45309", "#475569", "#7c3aed"][index % 5]} />)}
                </Pie>
                <ChartTooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Panel>
      </section>

      <section className="mt-6 grid gap-4 md:grid-cols-3">
        <StatusPanel title="Discovery" rows={[
          ["Configured OEMs", discovery.data?.configuredOems],
          ["Research Ready", discovery.data?.researchReadyOems],
          ["Plan Rows", discoveryPlan.data?.length],
        ]} />
        <StatusPanel title="Ingestion" rows={[
          ["Daily Jobs", schedule.data?.length],
          ["Recorded Jobs", jobs.data?.length],
          ["Latest Status", String(jobs.data?.[0]?.status ?? "No job history")],
        ]} />
        <StatusPanel title="Review Queue" rows={[
          ["Open Items", reviews.data?.length],
          ["Latest Review", String(reviews.data?.[0]?.reviewType ?? "No pending review")],
          ["Recent Activity", ws.logs.length],
        ]} />
      </section>

      <section className="mt-8">
        <div className="mb-4">
          <h2 className="text-2xl font-semibold">System Architecture</h2>
          <p className="mt-1 text-sm text-muted-foreground">Framed diagrams from project documentation, preserved without cropping or distortion.</p>
        </div>
        <div className="grid gap-5">
          {architectureCards.map((card) => <ArchitectureCard key={card.title} {...card} />)}
        </div>
      </section>

      <section className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {infoCards.map((card) => {
          const Icon = card.icon;
          return (
            <article key={card.title} className="rounded-[8px] border border-border/70 bg-white/54 p-4 shadow-sm transition hover:-translate-y-0.5 hover:shadow-[var(--shadow-soft)]">
              <Icon className="h-5 w-5 text-foreground/72" />
              <h3 className="mt-3 text-sm font-semibold">{card.title}</h3>
              <p className="mt-2 text-xs leading-5 text-muted-foreground">{card.text}</p>
            </article>
          );
        })}
      </section>

      <footer className="mt-8 rounded-[8px] border border-border/70 bg-foreground px-6 py-5 text-center text-background">
        <div className="text-xs uppercase tracking-wider text-background/60">Developed by</div>
        <div className="mt-1 text-xl font-semibold">Shounak Shelke</div>
      </footer>
    </main>
  );
}

function MetricCard({ label, value, icon: Icon }: { label: string; value: number; icon: React.ComponentType<{ className?: string }> }) {
  return (
    <div className="rounded-[8px] border border-border/70 bg-white/68 p-4">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase text-muted-foreground">{label}</span>
        <Icon className="h-4 w-4 text-muted-foreground" />
      </div>
      <div className="mt-3 text-3xl font-semibold">{value.toLocaleString()}</div>
    </div>
  );
}

function Panel({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <section className="rounded-[8px] border border-border/70 bg-white/54 p-5 shadow-sm">
      <div className="mb-3 flex items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold">{title}</h2>
          <p className="text-xs text-muted-foreground">{subtitle}</p>
        </div>
        <RefreshCw className="h-4 w-4 text-muted-foreground" />
      </div>
      {children}
    </section>
  );
}

function StatusPanel({ title, rows }: { title: string; rows: Array<[string, unknown]> }) {
  return (
    <section className="rounded-[8px] border border-border/70 bg-white/54 p-5 shadow-sm">
      <h2 className="text-sm font-semibold">{title}</h2>
      <dl className="mt-4 space-y-3">
        {rows.map(([label, value]) => (
          <div key={label} className="flex items-center justify-between gap-3 border-b border-border/50 pb-2 last:border-b-0">
            <dt className="text-xs text-muted-foreground">{label}</dt>
            <dd className="max-w-[55%] truncate text-right text-sm font-semibold">{formatUnknown(value)}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function ArchitectureCard({ title, image, caption, explanation, components, interaction }: typeof architectureCards[number]) {
  return (
    <article className="rounded-[8px] border border-border/70 bg-white/60 p-4 shadow-sm transition hover:-translate-y-0.5 hover:shadow-[var(--shadow-soft)]">
      <h3 className="text-lg font-semibold">{title}</h3>
      <figure className="mt-4 overflow-hidden rounded-[8px] border border-border/70 bg-neutral-950">
        <img src={image} alt={title} className="mx-auto h-auto w-full object-contain" loading="lazy" />
        <figcaption className="border-t border-white/10 px-4 py-2 text-center text-xs text-white/70">{caption}</figcaption>
      </figure>
      <div className="mt-4 grid gap-3 text-sm leading-6 text-foreground/82 lg:grid-cols-3">
        <p>{explanation}</p>
        <p><span className="font-semibold">Key components:</span> {components}</p>
        <p><span className="font-semibold">Interaction summary:</span> {interaction}</p>
      </div>
    </article>
  );
}

function normalizeMetrics(data?: Record<string, number>) {
  const entries = Object.entries(data ?? {});
  const byKey = (patterns: string[]) => entries.reduce((sum, [key, value]) => (
    patterns.some((pattern) => key.toLowerCase().includes(pattern)) ? sum + Number(value || 0) : sum
  ), 0);

  return {
    registry: byKey(["product", "vehicle", "registry"]),
    facts: byKey(["fact"]),
    conflicts: byKey(["conflict"]),
    reviews: byKey(["review"]),
  };
}

function formatUnknown(value: unknown) {
  if (value === undefined || value === null || value === "") return "0";
  if (typeof value === "number") return value.toLocaleString();
  return String(value);
}
