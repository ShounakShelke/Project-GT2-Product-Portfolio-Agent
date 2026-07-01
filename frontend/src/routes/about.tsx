import { createFileRoute } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { useState } from "react";
import {
  Compass,
  BarChart3,
  Scale,
  Search,
  FileOutput,
  Brain,
  Workflow,
  BookOpen,
  ArrowRight,
  Info,
} from "lucide-react";

export const Route = createFileRoute("/about")({
  head: () => ({
    meta: [
      { title: "About — Product Portfolio Agent" },
      {
        name: "description",
        content: "GT2 is a multi-agent product portfolio platform combining a knowledge graph, RAG pipeline and executive reporting.",
      },
    ],
  }),
  component: AboutPage,
});

const FEATURES = [
  { icon: Compass, title: "OEM Discovery", desc: "Auto-catalog commercial vehicle OEMs across geographies and segments." },
  { icon: BarChart3, title: "Portfolio Analysis", desc: "Structured lineups: categories, specs, powertrains and pricing signals." },
  { icon: Scale, title: "Benchmark Comparison", desc: "Side-by-side comparisons across payload, power, TCO and features." },
  { icon: Search, title: "Intelligent Search", desc: "RAG over curated PDFs, brochures and OEM spec sheets." },
  { icon: FileOutput, title: "Report Generation", desc: "One-click DOCX deliverables with sourcing and confidence." },
  { icon: Brain, title: "Deep Reasoning", desc: "Multi-agent decomposition, fact validation and conflict resolution." },
  { icon: Workflow, title: "Multi-Agent Pipeline", desc: "Specialist agents chained for classification, retrieval and synthesis." },
  { icon: BookOpen, title: "Executive Summaries", desc: "Boardroom-ready abstracts optimized for decision makers." },
];

const PIPELINE = [
  "Query Classification",
  "Research Planning",
  "Source Discovery",
  "Web Reading",
  "PDF Reading",
  "Fact Extraction",
  "Validation",
  "Conflict Resolution",
  "Knowledge Graph Update",
  "RAG Retrieval",
  "Competitive Analysis",
  "Decision Synthesis",
  "Report Generation",
  "Final Answer",
];

const STACK = [
  { name: "Frontend", detail: "React · TanStack · Tailwind" },
  { name: "FastAPI", detail: "Python backend gateway" },
  { name: "PostgreSQL", detail: "Structured data & metadata" },
  { name: "Neo4j", detail: "Knowledge graph store" },
  { name: "FAISS", detail: "Vector search index" },
  { name: "Celery", detail: "Async worker pipeline" },
  { name: "Docker", detail: "Container orchestration" },
  { name: "LLM + RAG", detail: "Grounded generation" },
];

const ARCH_NODES = [
  { id: "user", label: "User", x: 8, y: 42, color: "#4F84C4" },
  { id: "frontend", label: "Frontend", x: 22, y: 42, color: "#4F84C4" },
  { id: "api", label: "FastAPI", x: 38, y: 42, color: "#12C6B3" },
  { id: "agent", label: "Portfolio Agent", x: 54, y: 28, color: "#FF9900" },
  { id: "kg", label: "Neo4j KG", x: 54, y: 56, color: "#12C6B3" },
  { id: "vector", label: "FAISS Vector DB", x: 70, y: 56, color: "#12C6B3" },
  { id: "llm", label: "LLM", x: 70, y: 28, color: "#FF9900" },
  { id: "answer", label: "Final Answer", x: 88, y: 42, color: "#4F84C4" },
];

const ARCH_EDGES = [
  ["user", "frontend"],
  ["frontend", "api"],
  ["api", "agent"],
  ["api", "kg"],
  ["agent", "vector"],
  ["agent", "llm"],
  ["kg", "vector"],
  ["llm", "answer"],
  ["vector", "answer"],
  ["agent", "answer"],
];

function AboutPage() {
  return (
    <div className="mx-auto max-w-6xl px-6 py-10 space-y-16 relative">
      <FloatingArchitectureDiagram />

      <section className="text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1 text-xs text-muted-foreground">
          <span className="h-1.5 w-1.5 rounded-full bg-tata-ev" />
          Product Portfolio Agent
        </div>
        <h1 className="mt-4 text-4xl font-semibold tracking-tight text-foreground">Product Portfolio Agent</h1>
        <p className="mx-auto mt-3 max-w-2xl text-muted-foreground">
          An enterprise-grade multi-agent system that discovers OEM portfolios, benchmarks vehicles, and generates
          decision-ready reports — grounded in a knowledge graph and a curated retrieval index.
        </p>
      </section>

      <section>
        <SectionHeader eyebrow="Capabilities" title="What GT2 does" />
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 8 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.03 }}
              className="elev-card p-4"
            >
              <div className="flex h-8 w-8 items-center justify-center rounded-md bg-tata-blue/10 text-tata-blue">
                <f.icon className="h-4 w-4" />
              </div>
              <div className="mt-3 text-sm font-medium text-foreground">{f.title}</div>
              <div className="mt-1 text-xs text-muted-foreground leading-relaxed">{f.desc}</div>
            </motion.div>
          ))}
        </div>
      </section>

      <section>
        <SectionHeader eyebrow="Reasoning pipeline" title="How a question becomes an answer" />
        <div className="elev-card p-6">
          <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {PIPELINE.map((step, i) => (
              <motion.div
                key={step}
                initial={{ opacity: 0, x: -8 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.03 }}
                className="flex items-center gap-2.5 rounded-md border border-border bg-background px-3 py-2 text-sm"
              >
                <span className="flex h-5 w-5 items-center justify-center rounded-full bg-tata-blue text-white text-[10px] font-semibold">
                  {i + 1}
                </span>
                <span className="text-foreground">{step}</span>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section>
        <SectionHeader eyebrow="Architecture" title="Platform stack" />
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {STACK.map((s, i) => (
            <motion.div
              key={s.name}
              initial={{ opacity: 0, y: 8 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.03 }}
              className="elev-card p-4"
            >
              <div className="text-sm font-semibold text-foreground">{s.name}</div>
              <div className="mt-1 text-xs text-muted-foreground">{s.detail}</div>
            </motion.div>
          ))}
        </div>
      </section>

      <section>
        <SectionHeader eyebrow="Data flow" title="Request → grounded answer" />
        <div className="elev-card p-6">
          <ArchitectureDiagramInline />
        </div>
      </section>
    </div>
  );
}

function FloatingArchitectureDiagram() {
  const [open, setOpen] = useState(true);

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="fixed bottom-6 right-6 z-40 flex items-center gap-2 rounded-full border border-tata-blue/30 bg-white px-4 py-2.5 text-sm font-medium text-tata-blue shadow-lg hover:shadow-xl transition"
      >
        <Info className="h-4 w-4" />
        Architecture
      </button>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20, scale: 0.96 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      className="fixed bottom-6 right-6 z-40 w-[min(420px,calc(100vw-2rem))] rounded-2xl border border-border bg-white/95 backdrop-blur shadow-2xl overflow-hidden"
    >
      <div className="flex items-center justify-between border-b border-border px-4 py-3 bg-tata-blue/5">
        <div>
          <div className="text-sm font-semibold text-foreground">Architecture Overview</div>
          <div className="text-[11px] text-muted-foreground">How GT2 processes a request</div>
        </div>
        <button
          type="button"
          onClick={() => setOpen(false)}
          className="rounded-md px-2 py-1 text-xs text-muted-foreground hover:bg-muted"
        >
          Minimize
        </button>
      </div>
      <div className="p-4">
        <ArchitectureDiagramInline compact />
        <p className="mt-3 text-xs text-muted-foreground leading-relaxed">
          User queries flow through FastAPI into specialist agents. Neo4j and FAISS ground responses before the LLM
          synthesizes a concise, cited answer.
        </p>
      </div>
    </motion.div>
  );
}

function ArchitectureDiagramInline({ compact }: { compact?: boolean }) {
  const height = compact ? 140 : 180;

  return (
    <div className="relative w-full overflow-x-auto" style={{ height }}>
      <svg viewBox="0 0 100 70" className="h-full w-full min-w-[320px]">
        {ARCH_EDGES.map(([from, to]) => {
          const a = ARCH_NODES.find((n) => n.id === from)!;
          const b = ARCH_NODES.find((n) => n.id === to)!;
          return (
            <line
              key={`${from}-${to}`}
              x1={a.x}
              y1={a.y}
              x2={b.x}
              y2={b.y}
              stroke="#94A3B8"
              strokeWidth="0.6"
              markerEnd="url(#arrow)"
            />
          );
        })}
        <defs>
          <marker id="arrow" markerWidth="4" markerHeight="4" refX="3" refY="2" orient="auto">
            <path d="M0,0 L4,2 L0,4 Z" fill="#94A3B8" />
          </marker>
        </defs>
        {ARCH_NODES.map((node) => (
          <g key={node.id}>
            <rect
              x={node.x - 7}
              y={node.y - 4}
              width="14"
              height="8"
              rx="2"
              fill="#FFFFFF"
              stroke={node.color}
              strokeWidth="0.8"
            />
            <text
              x={node.x}
              y={node.y + 0.8}
              textAnchor="middle"
              fontSize="2.4"
              fill="#111827"
              fontWeight="500"
            >
              {node.label}
            </text>
          </g>
        ))}
      </svg>
      {!compact && (
        <div className="mt-4 flex flex-wrap items-center justify-center gap-3">
          {ARCH_NODES.map((n, i) => (
            <div key={n.id} className="flex items-center gap-3">
              <div
                className="rounded-lg border bg-background px-3 py-1.5 text-xs text-foreground shadow-sm"
                style={{ borderColor: n.color }}
              >
                {n.label}
              </div>
              {i < ARCH_NODES.length - 1 && i !== 3 && i !== 5 && i !== 6 && (
                <ArrowRight className="h-3 w-3 text-muted-foreground hidden sm:block" />
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function SectionHeader({ eyebrow, title }: { eyebrow: string; title: string }) {
  return (
    <div className="mb-5">
      <div className="text-[11px] uppercase tracking-wider text-tata-blue-2 font-medium">{eyebrow}</div>
      <h2 className="mt-1 text-xl font-semibold tracking-tight text-foreground">{title}</h2>
    </div>
  );
}
