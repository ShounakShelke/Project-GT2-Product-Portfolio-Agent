import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Download,
  Loader2,
  FileText,
  CheckCircle2,
  Sparkles,
} from "lucide-react";

import { useWorkspace } from "@/lib/workspace-context";
import { downloadBlob } from "@/lib/product-portfolio-api";
import type {
  PortfolioPreview,
  PortfolioVehicle,
} from "@/lib/product-portfolio-api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Checkbox } from "@/components/ui/checkbox";
import { toast } from "sonner";

export const Route = createFileRoute("/portfolio")({
  head: () => ({
    meta: [
      { title: "Portfolio Generator — Product Portfolio Agent" },
      {
        name: "description",
        content:
          "Generate a structured portfolio for any commercial vehicle OEM.",
      },
    ],
  }),
  component: PortfolioPage,
});

const PIPELINE = [
  "Research",
  "Knowledge Graph Sync",
  "Analysis",
  "Portfolio Compilation",
  "Report Generation",
];

const EXAMPLE_COMPANIES = [
  "Tata Motors",
  "Ashok Leyland",
  "Volvo",
  "Scania",
  "Eicher",
  "BYD",
  "Tesla Semi",
];

function deduplicateLogs(logs: string[]): string[] {
  if (!logs.length) return [];
  const result: string[] = [];
  let count = 1;
  for (let i = 0; i < logs.length; i++) {
    const current = logs[i];
    const next = logs[i + 1];
    if (current === next) {
      count++;
    } else {
      if (count === 1) {
        result.push(current);
      } else if (count <= 3) {
        result.push(`${current} (x${count})`);
      } else {
        result.push(`${current} (x3)`);
        result.push(`+${count - 3} more occurrences`);
      }
      count = 1;
    }
  }
  return result;
}

function PortfolioPage() {
  const { generatePortfolioArtifact, logs } = useWorkspace();
  const [company, setCompany] = useState("");
  const [opts, setOpts] = useState({
    specs: true,
    images: true,
    competitors: true,
    ev: true,
  });
  const [progress, setProgress] = useState(0);
  const [step, setStep] = useState(-1);
  const [done, setDone] = useState(false);
  const [running, setRunning] = useState(false);
  const [preview, setPreview] = useState<PortfolioPreview | null>(null);
  const [docx, setDocx] = useState<{ blob: Blob; filename: string } | null>(
    null,
  );
  const [localLogs, setLocalLogs] = useState<string[]>([]);

  async function generate() {
    const name = company.trim();
    if (!name || running) return;

    setRunning(true);
    setDone(false);
    setPreview(null);
    setDocx(null);
    setLocalLogs([]);
    setProgress(0);
    setStep(-1);

    const iv = setInterval(() => {
      setStep((s) => {
        const next = Math.min(s + 1, PIPELINE.length - 1);
        setProgress(Math.round(((next + 1) / PIPELINE.length) * 100));
        setLocalLogs((l) => [...l, `▸ ${PIPELINE[next]}`]);
        return next;
      });
    }, 900);

    try {
      const result = await generatePortfolioArtifact(name);
      setPreview(result.preview);
      setDocx({ blob: result.blob, filename: result.filename });
      setDone(true);
      setProgress(100);
      toast.success("Portfolio generated");
    } catch (error) {
      toast.error("Portfolio generation failed", {
        description:
          error instanceof Error ? error.message.slice(0, 120) : undefined,
      });
    } finally {
      clearInterval(iv);
      setRunning(false);
    }
  }

  const vehicles = preview
    ? preview.categories.flatMap((group) => group.vehicles)
    : [];

  return (
    <div className="mx-auto max-w-7xl px-6 py-8">
      <header className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight text-foreground">
          Portfolio Generator
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Generate a structured product portfolio for any commercial vehicle
          OEM.
        </p>
      </header>

      <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
        <div className="space-y-5">
          <section className="elev-card p-5">
            <Label
              htmlFor="company"
              className="text-xs uppercase tracking-wider text-muted-foreground"
            >
              Company
            </Label>
            <Input
              id="company"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              className="mt-2"
              placeholder="e.g. Tata Motors"
            />
          </section>

          <section className="elev-card p-5 space-y-3">
            <div className="text-sm font-medium text-foreground">
              Supports all commercial vehicle OEMs globally.
            </div>
            <p className="text-sm text-muted-foreground">
              Enter any company name to generate a portfolio.
            </p>
            <div className="text-xs uppercase tracking-wider text-muted-foreground">
              Examples
            </div>
            <div className="flex flex-wrap gap-2">
              {EXAMPLE_COMPANIES.map((name) => (
                <button
                  key={name}
                  type="button"
                  onClick={() => setCompany(name)}
                  className="rounded-full border border-border bg-background px-3 py-1 text-xs text-foreground hover:border-tata-blue-2 transition"
                >
                  {name}
                </button>
              ))}
            </div>
          </section>

          <section className="elev-card p-5">
            <div className="text-xs uppercase tracking-wider text-muted-foreground mb-3">
              Report options
            </div>
            <div className="space-y-2.5">
              {[
                ["specs", "Detailed specifications"],
                ["images", "Vehicle imagery"],
                ["competitors", "Competitor benchmarking"],
                ["ev", "Include EV lineup"],
              ].map(([k, label]) => (
                <label
                  key={k}
                  className="flex items-center gap-2.5 text-sm text-foreground"
                >
                  <Checkbox
                    checked={opts[k as keyof typeof opts]}
                    onCheckedChange={(v) =>
                      setOpts((s) => ({ ...s, [k]: Boolean(v) }))
                    }
                  />
                  {label}
                </label>
              ))}
            </div>
          </section>

          <Button
            className="w-full h-11 btn-brand text-sm font-medium sticky bottom-4"
            onClick={generate}
            disabled={running || !company.trim()}
          >
            {running ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Generating…
              </>
            ) : (
              <>
                <Sparkles className="mr-2 h-4 w-4" /> Generate Portfolio
              </>
            )}
          </Button>
        </div>

        <div className="space-y-5">
          <section className="elev-card p-5">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-xs uppercase tracking-wider text-muted-foreground">
                  Pipeline progress
                </div>
                <div className="mt-1 text-sm font-medium text-foreground">
                  {done
                    ? "✓ DOCX Ready"
                    : running
                      ? PIPELINE[Math.max(step, 0)]
                      : "Idle"}
                </div>
              </div>
              <div className="text-sm text-muted-foreground">{progress}%</div>
            </div>
            <div className="mt-3 h-1.5 w-full rounded-full bg-muted overflow-hidden">
              <motion.div
                className="h-full bg-tata-blue"
                initial={{ width: 0 }}
                animate={{ width: `${progress}%` }}
                transition={{ ease: "easeOut", duration: 0.4 }}
              />
            </div>
            <div className="mt-4 grid gap-2 sm:grid-cols-3">
              {PIPELINE.map((p, i) => {
                if (p === "Report Generation" && !done) return null;
                return (
                  <div
                    key={p}
                    className={`flex items-center gap-2 rounded-md border px-2.5 py-2 text-xs transition ${
                      i <= step
                        ? "border-tata-ev/40 bg-tata-ev/5 text-foreground"
                        : "border-border text-muted-foreground"
                    }`}
                  >
                    {i <= step ? (
                      <CheckCircle2 className="h-3.5 w-3.5 text-tata-ev" />
                    ) : (
                      <div className="h-3.5 w-3.5 rounded-full border border-muted-foreground/40" />
                    )}
                    {p}
                  </div>
                );
              })}
              {done && (
                <div className="flex items-center gap-2 rounded-md border border-tata-ev/40 bg-tata-ev/5 px-2.5 py-2 text-xs text-foreground transition">
                  <CheckCircle2 className="h-3.5 w-3.5 text-tata-ev" />✓ DOCX
                  Ready
                </div>
              )}
            </div>
          </section>

          <section className="elev-card p-5">
            <div className="flex items-center justify-between mb-3">
              <div className="text-sm font-medium text-foreground">
                Report preview{preview ? ` — ${preview.oem}` : ""}
              </div>
              <Button
                variant="outline"
                size="sm"
                disabled={!docx}
                onClick={() => {
                  if (docx) {
                    downloadBlob(docx.blob, docx.filename);
                    toast.success("DOCX downloaded");
                  }
                }}
                className="gap-1.5"
              >
                <Download className="h-3.5 w-3.5" /> Download DOCX
              </Button>
            </div>

            {preview ? (
              <>
                <div className="grid gap-3 sm:grid-cols-4">
                  <Stat
                    label="Segments"
                    value={String(preview.categories.length)}
                  />
                  <Stat label="Vehicles" value={String(vehicles.length)} />
                  <Stat
                    label="Upcoming"
                    value={String(preview.upcomingModels.length)}
                  />
                  <Stat
                    label="Sources"
                    value={String(preview.sources.length)}
                  />
                </div>
                <div className="mt-4 overflow-hidden rounded-lg border border-border">
                  <table className="w-full text-sm">
                    <thead className="bg-muted/60 text-xs uppercase tracking-wider text-muted-foreground">
                      <tr>
                        <th className="text-left px-3 py-2">Model</th>
                        <th className="text-left px-3 py-2">Category</th>
                        <th className="text-left px-3 py-2">GVW</th>
                        <th className="text-left px-3 py-2">Payload</th>
                        <th className="text-left px-3 py-2">Application</th>
                        <th className="text-right px-3 py-2">Trust</th>
                      </tr>
                    </thead>
                    <tbody>
                      {vehicles.map((v) => (
                        <VehicleRow
                          key={`${v.name}-${v.category}`}
                          vehicle={v}
                        />
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            ) : (
              <div className="rounded-lg border border-dashed border-border px-4 py-12 text-center text-sm text-muted-foreground">
                Enter a company name and generate a portfolio to see the live
                preview.
              </div>
            )}
          </section>

          <section className="elev-card p-5">
            <div className="text-sm font-medium text-foreground mb-2 flex items-center gap-2">
              <FileText className="h-4 w-4 text-muted-foreground" />
              Agent logs
            </div>
            <div className="rounded-lg bg-[#0F172A] text-[#E2E8F0] p-3 font-mono text-xs h-40 overflow-y-auto">
              <AnimatePresence initial={false}>
                {deduplicateLogs(
                  localLogs.length ? localLogs : logs.map((l) => l.message),
                ).map((l, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, y: 4 }}
                    animate={{ opacity: 1, y: 0 }}
                  >
                    {l}
                  </motion.div>
                ))}
              </AnimatePresence>
              {!localLogs.length && !logs.length && (
                <div className="text-slate-500">Waiting for run…</div>
              )}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}

function VehicleRow({ vehicle }: { vehicle: PortfolioVehicle }) {
  return (
    <tr className="border-t border-border">
      <td className="px-3 py-2 font-medium text-foreground">{vehicle.name}</td>
      <td className="px-3 py-2 text-muted-foreground">{vehicle.category}</td>
      <td className="px-3 py-2 text-muted-foreground">{vehicle.gvw || "—"}</td>
      <td className="px-3 py-2 text-muted-foreground">
        {vehicle.payload || "—"}
      </td>
      <td className="px-3 py-2 text-muted-foreground">
        {vehicle.application || "—"}
      </td>
      <td className="px-3 py-2 text-right">
        <span className="inline-flex items-center rounded-full bg-tata-ev/10 text-tata-ev px-2 py-0.5 text-xs font-medium">
          {Math.round((vehicle.trust?.score ?? 0) * 100)}%
        </span>
      </td>
    </tr>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-background px-3 py-2.5">
      <div className="text-[11px] uppercase tracking-wider text-muted-foreground">
        {label}
      </div>
      <div className="mt-0.5 text-lg font-semibold text-foreground">
        {value}
      </div>
    </div>
  );
}
