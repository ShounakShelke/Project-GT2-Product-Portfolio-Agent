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
} from "lucide-react";

export const Route = createFileRoute("/about")({
  head: () => ({
    meta: [
      { title: "About — Product Portfolio Agent" },
      {
        name: "description",
        content:
          "Profolio is a multi-agent product portfolio platform combining a knowledge graph, RAG pipeline and executive reporting.",
      },
    ],
  }),
  component: AboutPage,
});

const FEATURES = [
  {
    icon: Compass,
    title: "OEM Discovery",
    desc: "Auto-catalog commercial vehicle OEMs across geographies and segments.",
  },
  {
    icon: BarChart3,
    title: "Portfolio Analysis",
    desc: "Structured lineups: categories, specs, powertrains and pricing signals.",
  },
  {
    icon: Scale,
    title: "Benchmark Comparison",
    desc: "Side-by-side comparisons across payload, power, TCO and features.",
  },
  {
    icon: Search,
    title: "Intelligent Search",
    desc: "RAG over curated PDFs, brochures and OEM spec sheets.",
  },
  {
    icon: FileOutput,
    title: "Report Generation",
    desc: "One-click DOCX deliverables with sourcing and confidence.",
  },
  {
    icon: Brain,
    title: "Deep Reasoning",
    desc: "Multi-agent decomposition, fact validation and conflict resolution.",
  },
  {
    icon: Workflow,
    title: "Multi-Agent Pipeline",
    desc: "Specialist agents chained for classification, retrieval and synthesis.",
  },
  {
    icon: BookOpen,
    title: "Executive Summaries",
    desc: "Boardroom-ready abstracts optimized for decision makers.",
  },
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
  "User",
  "React Frontend",
  "FastAPI Backend",
  "Agentic Workflow Engine",
  "Knowledge Base (Spark/Delta)",
  "Neo4j Knowledge Graph",
  "FAISS Vector Store",
  "LLM Services",
  "Report Generation",
  "Final Response",
];

function AboutPage() {
  return (
    <div className="mx-auto max-w-6xl px-6 py-10 space-y-16">
      <section className="text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1 text-xs text-muted-foreground">
          <span className="h-1.5 w-1.5 rounded-full bg-tata-ev" />
          Product Portfolio Agent
        </div>
        <h1 className="mt-4 text-4xl font-semibold tracking-tight text-foreground">
          Product Portfolio Agent
        </h1>
        <p className="mx-auto mt-3 max-w-2xl text-muted-foreground">
          An enterprise-grade multi-agent system that discovers OEM portfolios,
          benchmarks vehicles, and generates decision-ready reports — grounded
          in a knowledge graph and a curated retrieval index.
        </p>
      </section>

      <section>
        <SectionHeader eyebrow="Capabilities" title="What Profolio does" />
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
              <div className="mt-3 text-sm font-medium text-foreground">
                {f.title}
              </div>
              <div className="mt-1 text-xs text-muted-foreground leading-relaxed">
                {f.desc}
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      <section>
        <SectionHeader
          eyebrow="Reasoning pipeline"
          title="How a question becomes an answer"
        />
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
              className="elev-card p-4 bg-white border border-border shadow-sm rounded-lg"
            >
              <div className="text-sm font-semibold text-foreground">
                {s.name}
              </div>
              <div className="mt-1 text-xs text-muted-foreground">
                {s.detail}
              </div>
            </motion.div>
          ))}
        </div>
      </section>

      <section>
        <SectionHeader eyebrow="Data flow" title="Request → grounded answer" />
        <div className="p-6 bg-white border border-border rounded-lg shadow-sm">
          <ArchitectureDiagramInline />
        </div>
      </section>
    </div>
  );
}

function ArchitectureDiagramInline() {
  return (
    <div className="w-full">
      <div className="flex flex-col md:flex-row flex-wrap items-center justify-center gap-4 py-8">
        {ARCH_NODES.map((node, index) => (
          <div
            key={node}
            className="flex flex-col md:flex-row items-center gap-4"
          >
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: index * 0.05 }}
              className="bg-white border-2 border-tata-blue/20 rounded-xl px-4 py-3 shadow-sm text-center min-w-[160px]"
            >
              <span className="text-sm font-medium text-slate-800">{node}</span>
            </motion.div>
            {index < ARCH_NODES.length - 1 && (
              <ArrowRight className="h-5 w-5 text-tata-blue/40 rotate-90 md:rotate-0" />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function SectionHeader({ eyebrow, title }: { eyebrow: string; title: string }) {
  return (
    <div className="mb-5">
      <div className="text-[11px] uppercase tracking-wider text-tata-blue font-medium">
        {eyebrow}
      </div>
      <h2 className="mt-1 text-xl font-semibold tracking-tight text-slate-900">
        {title}
      </h2>
    </div>
  );
}
