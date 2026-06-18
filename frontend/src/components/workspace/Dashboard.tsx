import { Mail, Phone, User, Sparkles, MessageCircle, LayoutDashboard, Layers, Workflow, Database, Brain } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";

const pipelineStages = [
  "Query Classification",
  "Research Planning",
  "Source Discovery",
  "Web Reading",
  "PDF Reading",
  "Fact Extraction",
  "Field Recovery",
  "Validation",
  "Conflict Resolution",
  "Registry Persistence",
  "Knowledge Graph Update",
  "Retrieval Assembly",
  "Response Style Classification",
  "Competitive Analysis",
  "Procurement Analysis",
  "Decision Synthesis",
  "Report Generation",
  "Final Answer Generation",
];

const layers = [
  { icon: <User className="h-4 w-4" />, name: "User & Frontend Layer", desc: "Fleet Managers, Product Analysts, OEM Strategy Teams interact via Chat, Portfolio Generator, and Dashboard." },
  { icon: <Brain className="h-4 w-4" />, name: "Query Intelligence Layer", desc: "Query Router → Planner Agent → Research Agent → Response Style Agent shape every request." },
  { icon: <Workflow className="h-4 w-4" />, name: "Discovery Layer", desc: "Unified Source Intelligence powered by Tavily + Firecrawl across OEM, Government and Commercial sources." },
  { icon: <Layers className="h-4 w-4" />, name: "Extraction & Recovery", desc: "Extraction Agent, Multi-Tier Recovery Pipeline and GVW Recovery Agent reconstruct missing fields." },
  { icon: <Sparkles className="h-4 w-4" />, name: "Validation Layer", desc: "Fact Validator, Rule Consistency Check and Data Quality Guard enforce trust before persistence." },
  { icon: <Database className="h-4 w-4" />, name: "Knowledge & Hybrid Retrieval", desc: "Vector DB, Graph DB and Object Storage power the Hybrid Retrieval Agent." },
  { icon: <Brain className="h-4 w-4" />, name: "Intelligence & AI Layer", desc: "Gemini LLM Hub (Vision, Text, Summarization) with Groq as fallback drives reasoning." },
  { icon: <LayoutDashboard className="h-4 w-4" />, name: "Output Layer", desc: "Chatbot, Portfolio Generator, System Alerts and System Logs surface results." },
];

const sources = [
  { tier: "Tier 1", label: "Official OEM Websites, Product Pages, Brochures, PDFs" },
  { tier: "Tier 2", label: "Government Sources — Vahan, ICAT, ARAI, MoRTH" },
  { tier: "Tier 3", label: "Commercial Sources — Cardekho Trucks, Truck Junction, 91Trucks, TrucksBuses" },
  { tier: "Tier 4", label: "Dealer & Fleet Sources" },
  { tier: "Tier 5", label: "Gemini-assisted Research, Groq-assisted Recovery" },
];

export function Dashboard() {
  const { togglePanel } = useWorkspace();

  return (
    <main className="mx-auto max-w-6xl px-6 pb-16 pt-24">
      {/* Hero */}
      <section className="glass-strong relative overflow-hidden rounded-[28px] p-10 shadow-[var(--shadow-soft)]">
        <div className="absolute -right-20 -top-20 h-72 w-72 rounded-full bg-primary/15 blur-3xl" />
        <div className="absolute -bottom-24 -left-10 h-72 w-72 rounded-full bg-card/40 blur-3xl" />
        <div className="relative">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-primary">
            <Sparkles className="h-3 w-3" /> DRAF · Deep Research Agent Flow
          </span>
          <h1 className="mt-5 max-w-3xl text-5xl font-semibold leading-[1.05] tracking-tight">
            Product Portfolio Agent
          </h1>
          <p className="mt-3 max-w-2xl text-base text-muted-foreground">
            An AI-powered Commercial Vehicle Research & Portfolio Intelligence Platform — grounded in
            vector search, knowledge graphs and verified structured data.
          </p>
          <div className="mt-7 flex flex-wrap gap-3">
            <button
              onClick={() => togglePanel("chat")}
              className="flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90"
            >
              <MessageCircle className="h-4 w-4" /> Open Chat
            </button>
            <button
              onClick={() => togglePanel("portfolio")}
              className="glass flex items-center gap-2 rounded-full px-5 py-2.5 text-sm font-semibold transition hover:bg-white/80"
            >
              <LayoutDashboard className="h-4 w-4" /> Generate Portfolio
            </button>
          </div>
        </div>
      </section>

      {/* System Architecture */}
      <section className="mt-8 grid gap-4 lg:grid-cols-2">
        <div className="glass rounded-3xl p-6">
          <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">System Architecture</h3>
          <p className="mt-1 text-xs text-muted-foreground">Eight orchestrated layers from user interaction to output.</p>
          <ul className="mt-4 space-y-3">
            {layers.map((l) => (
              <li key={l.name} className="flex gap-3 rounded-2xl border border-border/40 p-3">
                <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-primary/10 text-primary">{l.icon}</span>
                <div className="min-w-0">
                  <div className="text-sm font-semibold">{l.name}</div>
                  <div className="text-xs text-muted-foreground">{l.desc}</div>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="space-y-4">
          <div className="glass rounded-3xl p-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">Unified Multi-Tier Source Intelligence</h3>
            <p className="mt-1 text-xs text-muted-foreground">Five confidence-weighted tiers feed every research stage.</p>
            <ul className="mt-4 space-y-2">
              {sources.map((s) => (
                <li key={s.tier} className="flex items-start gap-3 rounded-2xl border border-border/40 p-3 text-sm">
                  <span className="rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary">{s.tier}</span>
                  <span className="text-foreground/85">{s.label}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="glass rounded-3xl p-6">
            <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">LLM Hub</h3>
            <p className="mt-2 text-sm text-foreground/85">
              <strong>Gemini</strong> is the primary reasoning engine — Vision, Text Generation and Summarization.
              <strong> Groq</strong> is used only as fallback.
              <strong> Tavily</strong> drives live web search, <strong>Firecrawl</strong> handles website scraping,
              and <strong>Gemini Vision</strong> validates images.
            </p>
          </div>
        </div>
      </section>

      {/* 16-stage pipeline */}
      <section className="mt-8 glass rounded-3xl p-6">
        <h3 className="text-sm font-semibold uppercase tracking-wider text-primary">DRAF Research Pipeline</h3>
        <p className="mt-1 text-xs text-muted-foreground">Sixteen orchestrated stages per query — discovery → extraction → validation → reasoning → reporting.</p>
        <ol className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {pipelineStages.map((s, i) => (
            <li key={s} className="flex items-center gap-3 rounded-2xl border border-border/40 bg-white/30 p-3 text-sm">
              <span className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-primary/10 text-[11px] font-semibold text-primary">
                {i}
              </span>
              <span className="font-medium">{s}</span>
            </li>
          ))}
        </ol>
      </section>

      {/* Developer / Contact */}
      <section className="mt-8 glass-strong rounded-3xl p-8 text-center">
        <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Developed by</div>
        <div className="mt-1 text-2xl font-semibold tracking-tight">Shounak Shelke</div>
        <div className="mt-4 flex flex-wrap items-center justify-center gap-3 text-sm">
          <a href="tel:+919422940241" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/80">
            <Phone className="h-3.5 w-3.5 text-primary" /> +91 94229 40241
          </a>
          <a href="mailto:shelkeshounak1@gmail.com" className="glass flex items-center gap-2 rounded-full px-4 py-2 transition hover:bg-white/80">
            <Mail className="h-3.5 w-3.5 text-primary" /> shelkeshounak1@gmail.com
          </a>
        </div>
      </section>
    </main>
  );
}
