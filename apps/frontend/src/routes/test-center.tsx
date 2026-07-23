import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Play,
  CheckCircle2,
  Loader2,
  Download,
  FileText,
  RotateCw,
  XCircle,
} from "lucide-react";

import {
  generatePortfolioPreview,
  generateTestingDocx,
  getGraphHealth,
  getHealth,
  getRetrievalDiagnostics,
  queryResearch,
  downloadBlob,
  runCypherQuery,
} from "@/lib/product-portfolio-api";
import { pickRandomTestingScenario } from "@/lib/testing-samples";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";

export const Route = createFileRoute("/test-center")({
  head: () => ({
    meta: [{ title: "Test Center — Product Portfolio Agent" }],
  }),
  component: TestCenterPage,
});

type Status = "pending" | "running" | "passed" | "failed";
type Test = {
  id: string;
  name: string;
  description: string;
  status: Status;
  ms?: number;
};

const INITIAL: Test[] = [
  {
    id: "api",
    name: "API Health",
    description: "FastAPI /health endpoint reachable",
    status: "pending",
  },
  {
    id: "kg",
    name: "Knowledge Graph",
    description: "Neo4j connection + Cypher round-trip",
    status: "pending",
  },
  {
    id: "rag",
    name: "RAG Pipeline",
    description: "FAISS retrieval on sample query",
    status: "pending",
  },
  {
    id: "chat1",
    name: "Chatbot · General",
    description: "Random general question",
    status: "pending",
  },
  {
    id: "chat2",
    name: "Chatbot · Comparison",
    description: "Random comparison question",
    status: "pending",
  },
  {
    id: "portfolio",
    name: "Portfolio Generator",
    description: "Generate portfolio for random OEM",
    status: "pending",
  },
  {
    id: "report",
    name: "Report Generation",
    description: "Assemble DOCX summary",
    status: "pending",
  },
];

function TestCenterPage() {
  const [tests, setTests] = useState<Test[]>(INITIAL);
  const [running, setRunning] = useState(false);
  const [done, setDone] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [reportBlob, setReportBlob] = useState<{
    blob: Blob;
    filename: string;
  } | null>(null);

  function updateTest(id: string, patch: Partial<Test>) {
    setTests((prev) => prev.map((t) => (t.id === id ? { ...t, ...patch } : t)));
  }

  async function runTest(id: string, fn: () => Promise<void>) {
    const started = performance.now();
    updateTest(id, { status: "running" });
    setLogs((l) => [
      ...l,
      `▸ Running ${INITIAL.find((t) => t.id === id)?.name}…`,
    ]);
    try {
      await fn();
      const ms = Math.round(performance.now() - started);
      updateTest(id, { status: "passed", ms });
      setLogs((l) => [
        ...l,
        `  ✓ ${INITIAL.find((t) => t.id === id)?.name} passed (${ms}ms)`,
      ]);
    } catch (error) {
      updateTest(id, { status: "failed" });
      setLogs((l) => [
        ...l,
        `  ✗ ${INITIAL.find((t) => t.id === id)?.name} failed: ${error instanceof Error ? error.message : "error"}`,
      ]);
      throw error;
    }
  }

  async function run() {
    setRunning(true);
    setDone(false);
    setReportBlob(null);
    setLogs([]);
    setTests(INITIAL);

    const scenario = pickRandomTestingScenario();
    const reports: unknown[] = [];
    const conversation: unknown[] = [];

    try {
      await runTest("api", async () => {
        const health = await getHealth();
        if (health.status !== "ok") throw new Error("Health check failed");
      });

      await runTest("kg", async () => {
        const graph = await getGraphHealth();
        if (!graph.connected)
          throw new Error(graph.error ?? "Neo4j not connected");
        const rows = await runCypherQuery("MATCH (n) RETURN count(n) AS count");
        if (!rows.length) throw new Error("Cypher returned no rows");
      });

      await runTest("rag", async () => {
        const diag = await getRetrievalDiagnostics(
          "Tata Motors commercial vehicles",
        );
        if (typeof diag.sourceCount !== "number")
          throw new Error("Invalid diagnostics response");
      });

      await runTest("chat1", async () => {
        const report = await queryResearch(scenario.comparisonQuery);
        if (!report.answer.trim()) throw new Error("Empty chat response");
        reports.push(report);
        conversation.push({ role: "user", content: scenario.comparisonQuery });
        conversation.push({
          role: "assistant",
          content: report.answer,
          report,
        });
      });

      await runTest("chat2", async () => {
        const report = await queryResearch(scenario.reasoningQuery);
        if (!report.answer.trim()) throw new Error("Empty chat response");
        reports.push(report);
        conversation.push({ role: "user", content: scenario.reasoningQuery });
        conversation.push({
          role: "assistant",
          content: report.answer,
          report,
        });
      });

      await runTest("portfolio", async () => {
        const preview = await generatePortfolioPreview(scenario.company);
        if (!preview.categories.length && !preview.upcomingModels.length) {
          throw new Error("Portfolio preview empty");
        }
      });

      await runTest("report", async () => {
        const blob = await generateTestingDocx({
          conversation,
          reports,
          metadata: { workflow: "test-center", company: scenario.company },
          timestamps: {
            startedAt: new Date().toISOString(),
            completedAt: new Date().toISOString(),
          },
        });
        if (blob.size < 100) throw new Error("DOCX too small");
        setReportBlob({
          blob,
          filename: `gt2_test_report_${new Date().toISOString().slice(0, 10)}.docx`,
        });
      });

      setDone(true);
      toast.success("System test completed");
    } catch {
      toast.error("One or more tests failed");
    } finally {
      setRunning(false);
    }
  }

  const passed = tests.filter((t) => t.status === "passed").length;
  const failed = tests.filter((t) => t.status === "failed").length;

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <header className="mb-6 flex items-start justify-between gap-4 flex-wrap">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-foreground">
            Test Center
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            End-to-end validation across APIs, knowledge graph, RAG and
            portfolio generation.
          </p>
        </div>
        <div className="flex items-center gap-2">
          {reportBlob && (
            <Button
              variant="outline"
              onClick={() => {
                downloadBlob(reportBlob.blob, reportBlob.filename);
                toast.success("DOCX downloaded");
              }}
              className="gap-1.5"
            >
              <Download className="h-4 w-4" />
              Download DOCX
            </Button>
          )}
          <Button
            className="btn-brand gap-1.5 h-10 px-4"
            onClick={run}
            disabled={running}
          >
            {running ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" /> Running…
              </>
            ) : done ? (
              <>
                <RotateCw className="h-4 w-4" /> Run again
              </>
            ) : (
              <>
                <Play className="h-4 w-4" /> Run System Test
              </>
            )}
          </Button>
        </div>
      </header>

      <div className="grid gap-3 sm:grid-cols-4 mb-6">
        <Metric label="Total tests" value={tests.length} />
        <Metric label="Passed" value={passed} accent="text-tata-ev" />
        <Metric label="Failed" value={failed} accent="text-destructive" />
        <Metric
          label="Status"
          value={done ? "Completed" : running ? "Running" : "Idle"}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_360px]">
        <section className="elev-card p-2">
          <div className="divide-y divide-border">
            {tests.map((t) => (
              <div key={t.id} className="flex items-center gap-3 px-4 py-3">
                <StatusIcon status={t.status} />
                <div className="flex-1 min-w-0">
                  <div className="text-sm font-medium text-foreground">
                    {t.name}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    {t.description}
                  </div>
                </div>
                <div className="text-xs text-muted-foreground tabular-nums">
                  {t.ms ? `${t.ms} ms` : ""}
                </div>
              </div>
            ))}
          </div>
        </section>

        <aside className="elev-card p-4">
          <div className="text-sm font-medium text-foreground mb-2 flex items-center gap-2">
            <FileText className="h-4 w-4 text-muted-foreground" />
            Live logs
          </div>
          <div className="rounded-lg bg-[#0F172A] text-[#E2E8F0] p-3 font-mono text-xs h-[380px] overflow-y-auto">
            <AnimatePresence initial={false}>
              {logs.map((l, i) => (
                <motion.div
                  key={i}
                  initial={{ opacity: 0, y: 4 }}
                  animate={{ opacity: 1, y: 0 }}
                >
                  {l}
                </motion.div>
              ))}
            </AnimatePresence>
            {!logs.length && (
              <div className="text-slate-500">
                Idle — click "Run System Test" to begin.
              </div>
            )}
          </div>
        </aside>
      </div>

      {done && failed === 0 && (
        <motion.div
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-6 elev-card p-5 border-tata-ev/40 bg-tata-ev/5"
        >
          <div className="flex items-center gap-2 text-tata-ev text-sm font-medium">
            <CheckCircle2 className="h-4 w-4" />
            Test completed successfully
          </div>
          <p className="mt-1.5 text-sm text-muted-foreground">
            All {tests.length} checks passed against the live FastAPI backend.
          </p>
        </motion.div>
      )}
    </div>
  );
}

function StatusIcon({ status }: { status: Status }) {
  if (status === "running")
    return <Loader2 className="h-4 w-4 animate-spin text-tata-blue" />;
  if (status === "passed")
    return <CheckCircle2 className="h-4 w-4 text-tata-ev" />;
  if (status === "failed")
    return <XCircle className="h-4 w-4 text-destructive" />;
  return (
    <div className="h-3.5 w-3.5 rounded-full border border-muted-foreground/40" />
  );
}

function Metric({
  label,
  value,
  accent,
}: {
  label: string;
  value: string | number;
  accent?: string;
}) {
  return (
    <div className="elev-card p-4">
      <div className="text-[11px] uppercase tracking-wider text-muted-foreground">
        {label}
      </div>
      <div
        className={`mt-1 text-2xl font-semibold text-foreground ${accent ?? ""}`}
      >
        {value}
      </div>
    </div>
  );
}
