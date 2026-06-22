import { useMemo, useState } from "react";
import {
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  FileDown,
  Loader2,
  RotateCcw,
  X,
} from "lucide-react";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/lib/workspace-context";
import { portfolioFeatures } from "@/lib/dashboard-content";
import {
  downloadBlob,
  fixedPortfolioColumns,
  type PortfolioPreview,
  type PortfolioVehicle,
} from "@/lib/product-portfolio-api";
import { cn } from "@/lib/utils";

const categoryOrder = ["THREE_WHEELER", "SCV", "LCV", "ICV", "MCV", "HCV", "BUS", "VAN", "OTHER"];

/** All 34 OEMs in the registry. `special` = backed by canonical JSON file. */
const OEM_COMPANIES: { name: string; short: string; special?: boolean }[] = [
  { name: "Altigreen", short: "Altigreen" },
  { name: "Arrival", short: "Arrival" },
  { name: "Ashok Leyland", short: "Ashok Leyland" },
  { name: "Ashwa Mobility", short: "Ashwa Mobility" },
  { name: "Atul Auto", short: "Atul Auto" },
  { name: "Blue Energy Motors", short: "Blue Energy" },
  { name: "DAF Trucks", short: "DAF Trucks" },
  { name: "BharatBenz (Daimler India)", short: "BharatBenz" },
  { name: "Einride", short: "Einride" },
  { name: "Eka Mobility", short: "Eka Mobility" },
  { name: "Euler Motors", short: "Euler Motors" },
  { name: "Force Motors", short: "Force Motors" },
  { name: "GreenPower Motor", short: "GreenPower" },
  { name: "Isuzu India", short: "Isuzu India" },
  { name: "JBM Auto", short: "JBM Auto" },
  { name: "Kinetic Green", short: "Kinetic Green" },
  { name: "Lion Electric", short: "Lion Electric" },
  { name: "Montra Electric", short: "Montra Electric" },
  { name: "Nikola", short: "Nikola" },
  { name: "Olectra Greentech", short: "Olectra" },
  { name: "Omega Seiki Mobility", short: "Omega Seiki" },
  { name: "Piaggio Vehicles India", short: "Piaggio" },
  { name: "Proterra", short: "Proterra" },
  { name: "Scania India", short: "Scania India" },
  { name: "SML Isuzu", short: "SML Isuzu" },
  { name: "Strom Motors", short: "Strom Motors" },
  { name: "Switch Mobility", short: "Switch Mobility" },
  { name: "Tata Motors CV", short: "Tata Motors CV", special: true },
  { name: "Vayve Mobility", short: "Vayve Mobility" },
  { name: "VE Commercial Vehicles (Eicher)", short: "VECV / Eicher" },
  { name: "Volta Trucks", short: "Volta Trucks" },
  { name: "Volvo Buses India", short: "Volvo Buses" },
  { name: "Wardwizard Innovations", short: "Wardwizard" },
  { name: "XOS Trucks", short: "XOS Trucks" },
];

const PLACEHOLDER_PATTERNS = [
  /^specification available/i,
  /^available on request/i,
  /^not publicly available/i,
  /^n\/a$/i,
  /^-+$/,
];

/** Ordered steps shown in the progress UI while generating */
const PIPELINE_STEPS = [
  "Resolving OEM registry",
  "Discovering sources",
  "Reading pages & PDFs",
  "Extracting facts",
  "Validating & scoring",
  "Assembling preview",
  "Rendering DOCX",
];

function displayField(value: string, fallback = "—") {
  const trimmed = value?.trim() ?? "";
  if (!trimmed || PLACEHOLDER_PATTERNS.some((p) => p.test(trimmed))) return fallback;
  return (
    trimmed
      .replace(/,\s*specification available/gi, "")
      .replace(/specification available,?\s*/gi, "")
      .trim() || fallback
  );
}

export function PortfolioPanel() {
  const { activePanel, setActivePanel, generatePortfolioArtifact } = useWorkspace();
  const open = activePanel === "portfolio";

  const [company, setCompany] = useState("");
  const [preview, setPreview] = useState<PortfolioPreview | null>(null);
  const [docx, setDocx] = useState<{ blob: Blob; filename: string } | null>(null);
  const [running, setRunning] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [previewOpen, setPreviewOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /** Simulate pipeline step progression in the UI while backend is running */
  const tickSteps = () => {
    setStepIndex(0);
    let i = 0;
    const iv = setInterval(() => {
      i += 1;
      setStepIndex(i);
      if (i >= PIPELINE_STEPS.length - 1) clearInterval(iv);
    }, 900);
    return iv;
  };

  const generate = async () => {
    const name = company.trim();
    if (!name || running) return;
    setRunning(true);
    setError(null);
    setPreview(null);
    setDocx(null);
    setPreviewOpen(false);
    const iv = tickSteps();
    try {
      const result = await generatePortfolioArtifact(name);
      setPreview(result.preview);
      setDocx({ blob: result.blob, filename: result.filename });
      toast.success("Portfolio ready", { description: "Download or preview below." });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Portfolio generation failed";
      setError(message);
      toast.error("Portfolio generation failed", { description: message.slice(0, 120) });
    } finally {
      clearInterval(iv);
      setRunning(false);
    }
  };

  const reset = () => {
    setPreview(null);
    setDocx(null);
    setPreviewOpen(false);
    setError(null);
    setCompany("");
    setStepIndex(0);
  };

  const download = () => {
    if (!docx) return;
    downloadBlob(docx.blob, docx.filename);
    toast.success("Download started");
  };

  const grouped = useMemo(() => {
    if (!preview) return [];
    return [...preview.categories].sort((a, b) => {
      const ai = categoryOrder.indexOf(a.category);
      const bi = categoryOrder.indexOf(b.category);
      return (ai === -1 ? 999 : ai) - (bi === -1 ? 999 : bi);
    });
  }, [preview]);

  const progress = running
    ? Math.round(((stepIndex + 1) / PIPELINE_STEPS.length) * 100)
    : 100;

  return (
    <aside
      className={cn(
        "panel-card-border fixed right-3 top-20 bottom-3 z-40 box-border flex w-[min(600px,calc(100vw-24px))] flex-col rounded-[22px] transition-transform duration-500 ease-[cubic-bezier(0.32,0.72,0,1)]",
        "glass-strong shadow-[var(--shadow-float)]",
        open ? "translate-x-0" : "pointer-events-none translate-x-[116%]",
      )}
      aria-hidden={open ? undefined : true}
    >
      {/* ── Header ─────────────────────────────────────── */}
      <header className="shrink-0 border-b border-border/60 px-5 py-4">
        <div className="flex items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-2">
            <Briefcase className="h-4 w-4 shrink-0 text-primary" />
            <div className="min-w-0">
              <h2 className="text-sm font-semibold">Portfolio Generator</h2>
              <p className="text-[11px] text-muted-foreground">Enter a company name to generate a report</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setActivePanel(null)}
            className="grid h-7 w-7 shrink-0 place-items-center rounded-full hover:bg-foreground/5"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </header>

      {/* ── Body ───────────────────────────────────────── */}
      <ScrollArea className="min-h-0 flex-1">
        <div className="box-border space-y-5 p-5">
          {/* Company input */}
          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Company name
            </label>
            <input
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && generate()}
              placeholder="e.g. Tata Motors Commercial Vehicles"
              disabled={running}
              className="box-border w-full rounded-2xl border border-border/50 bg-white/45 px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30"
            />
            <p className="text-[11px] text-muted-foreground">
              Type any commercial vehicle OEM. DRAF will discover, extract, and validate the lineup automatically.
            </p>
          </div>

          {/* Feature list (hidden while result is ready) */}
          {!docx && !running && (
            <div className="rounded-2xl border border-border/50 bg-white/35 p-4 text-sm">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                What you&apos;ll get
              </div>
              <ol className="mt-3 space-y-2">
                {portfolioFeatures.slice(0, 4).map((f, i) => (
                  <li key={f} className="flex gap-2 text-[13px] leading-relaxed text-foreground/85">
                    <span className="font-semibold text-primary">{i + 1}.</span>
                    <span>{f}</span>
                  </li>
                ))}
              </ol>
            </div>
          )}

          {/* ── Supported OEMs ─────────────────────────────── */}
          {!docx && !running && (
            <div className="rounded-2xl border border-border/50 bg-white/35 p-4">
              <div className="flex items-center justify-between">
                <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                  Supported Companies
                </div>
                <span className="rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-bold text-primary">
                  {OEM_COMPANIES.length}
                </span>
              </div>
              <p className="mt-1.5 text-[10.5px] text-muted-foreground/70">
                <span className="inline-block h-2 w-2 rounded-full bg-amber-400 mr-1" />
                Gold = JSON-backed canonical source &nbsp;·&nbsp; Others use live web research
              </p>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {OEM_COMPANIES.map((oem) => (
                  <button
                    key={oem.name}
                    type="button"
                    title={oem.name}
                    onClick={() => setCompany(oem.name)}
                    className={cn(
                      "rounded-full border px-2.5 py-1 text-[10.5px] font-medium transition-all",
                      "hover:scale-105 active:scale-95 cursor-pointer",
                      oem.special
                        ? "border-amber-400/60 bg-amber-50/60 text-amber-800 hover:bg-amber-100/80"
                        : "border-border/50 bg-white/40 text-foreground/75 hover:bg-white/70 hover:text-foreground",
                    )}
                  >
                    {oem.special && (
                      <span className="mr-1 text-amber-500">★</span>
                    )}
                    {oem.short}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Pipeline progress */}
          {running && (
            <div className="space-y-3 rounded-2xl border border-border/50 bg-white/35 p-4">
              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span className="flex items-center gap-1.5 font-medium">
                  <Loader2 className="h-3.5 w-3.5 animate-spin text-primary" />
                  Generating portfolio…
                </span>
                <span className="font-semibold text-primary">{progress}%</span>
              </div>

              <Progress value={progress} className="h-1.5" />

              {/* Step list */}
              <ol className="space-y-1 pt-1">
                {PIPELINE_STEPS.map((step, i) => {
                  const done = i < stepIndex;
                  const active = i === stepIndex;
                  return (
                    <li key={step} className="flex items-center gap-2 text-[11.5px]">
                      {done ? (
                        <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-500" />
                      ) : active ? (
                        <Loader2 className="h-3.5 w-3.5 shrink-0 animate-spin text-primary" />
                      ) : (
                        <span className="h-3.5 w-3.5 shrink-0 rounded-full border border-border/50" />
                      )}
                      <span
                        className={cn(
                          "transition-colors",
                          done && "text-muted-foreground line-through",
                          active && "font-semibold text-foreground",
                          !done && !active && "text-muted-foreground/60",
                        )}
                      >
                        {step}
                      </span>
                    </li>
                  );
                })}
              </ol>
            </div>
          )}

          {/* Error */}
          {error && (
            <p className="rounded-2xl border border-destructive/30 bg-destructive/5 px-4 py-3 text-xs leading-5 text-destructive">
              {error}
            </p>
          )}

          {/* ── Result card ──────────────────────────────── */}
          {docx && (
            <div className="box-border space-y-3 rounded-2xl border border-border/50 bg-white/35 p-4">
              {/* Ready banner */}
              <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                  <div className="text-[11px] font-semibold uppercase tracking-wider text-emerald-700">
                    Portfolio Ready
                  </div>
                </div>
                <div className="mt-1.5 break-all text-sm font-semibold">{docx.filename}</div>
                <div className="text-[11px] text-muted-foreground">
                  Generated at {new Date().toLocaleTimeString()} &nbsp;·&nbsp;{" "}
                  {preview?.categories.reduce((s, g) => s + g.vehicles.length, 0)} vehicles
                </div>
              </div>

              {/* Action buttons */}
              <div className="flex flex-col gap-2">
                <button
                  type="button"
                  onClick={download}
                  className="box-border flex w-full items-center justify-center gap-2 rounded-full bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90"
                >
                  <Download className="h-4 w-4" /> Download DOCX
                </button>

                <button
                  type="button"
                  onClick={() => setPreviewOpen((v) => !v)}
                  className="box-border flex w-full items-center justify-center gap-2 rounded-full border-2 border-border/60 bg-white/45 px-4 py-3 text-sm font-semibold transition hover:bg-white/70"
                >
                  {previewOpen ? (
                    <>
                      <ChevronUp className="h-4 w-4" /> Hide Report Preview
                    </>
                  ) : (
                    <>
                      <ChevronDown className="h-4 w-4" /> View Report Preview
                    </>
                  )}
                </button>
              </div>

              {/* ── Inline preview — fully scrollable table ─ */}
              {previewOpen && preview && (
                <div className="space-y-4 rounded-2xl border-2 border-border/60 bg-white/45 p-4">
                  <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                    {preview.oem} — Report Preview
                  </p>

                  {grouped.map((group) => (
                    <div key={`doc-preview-${group.category}`} className="space-y-2">
                      <div className="text-[11px] font-bold uppercase tracking-widest text-primary">
                        {group.category}
                        <span className="ml-2 font-normal text-muted-foreground">
                          ({group.vehicles.length})
                        </span>
                      </div>
                      {/* Horizontally scrollable wrapper */}
                      <div className="overflow-x-auto rounded-xl border border-border/50">
                        <VehicleTable vehicles={group.vehicles} category={group.category} />
                      </div>
                    </div>
                  ))}

                  {preview.upcomingModels.length > 0 && (
                    <div className="space-y-2">
                      <div className="text-[11px] font-bold uppercase tracking-widest text-primary">
                        Upcoming Models
                      </div>
                      {preview.upcomingModels.map((m) => (
                        <div
                          key={`${m.name}-${m.source_url}`}
                          className="rounded-xl border border-border/40 bg-white/45 p-3 text-xs leading-5"
                        >
                          <div className="font-semibold">{m.name}</div>
                          <div className="text-muted-foreground">
                            {m.vehicle_type} | {m.expected_launch}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {/* Reset */}
              <button
                type="button"
                onClick={reset}
                className="box-border flex w-full items-center justify-center gap-2 rounded-full border border-border/50 bg-transparent px-4 py-2 text-xs font-medium text-muted-foreground transition hover:bg-white/40"
              >
                <RotateCcw className="h-3.5 w-3.5" /> Generate another
              </button>
            </div>
          )}

          {/* ── Standalone preview (before docx is ready) ─ */}
          {preview && !docx && (
            <section className="space-y-4">
              {grouped.map((group) => (
                <div key={group.category} className="rounded-2xl border border-border/50 bg-white/35 p-4">
                  <div className="mb-3 flex items-center justify-between">
                    <h3 className="text-sm font-semibold">{group.category}</h3>
                    <span className="text-xs text-muted-foreground">{group.vehicles.length} models</span>
                  </div>
                  <div className="overflow-x-auto rounded-xl border border-border/50">
                    <VehicleTable vehicles={group.vehicles} category={group.category} />
                  </div>
                </div>
              ))}
            </section>
          )}
        </div>
      </ScrollArea>

      {/* ── Footer generate button ───────────────────── */}
      {!docx && (
        <footer className="shrink-0 border-t border-border/60 p-4">
          <button
            type="button"
            onClick={generate}
            disabled={running || !company.trim()}
            className="box-border flex w-full items-center justify-center gap-2 rounded-full bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90 disabled:opacity-50"
          >
            <FileDown className="h-4 w-4" />
            {running ? "Generating…" : "Generate Portfolio"}
          </button>
        </footer>
      )}
    </aside>
  );
}

/* ── Vehicle table ──────────────────────────────────────────── */
function VehicleTable({ vehicles }: { vehicles: PortfolioVehicle[]; category: string }) {
  return (
    <table className="w-full min-w-[920px] border-collapse text-left text-[11.5px]">
      <thead className="bg-primary text-primary-foreground">
        <tr>
          {[...fixedPortfolioColumns, "Trust"].map((col) => (
            <th
              key={col}
              className="whitespace-nowrap border-b border-primary/30 px-3 py-2 font-semibold"
            >
              {col}
            </th>
          ))}
        </tr>
      </thead>
      <tbody>
        {vehicles.map((vehicle) => (
          <tr
            key={`${vehicle.manufacturer}-${vehicle.name}`}
            className="border-t border-border/50 align-top odd:bg-white/20 even:bg-white/5"
          >
            {/* Image */}
            <td className="w-20 border-r border-border/25 px-2 py-2">
              {vehicle.image.url ? (
                <img
                  src={vehicle.image.url}
                  alt=""
                  className="h-12 w-[68px] object-contain"
                  loading="lazy"
                />
              ) : (
                <span className="block h-12 w-[68px] rounded bg-border/20" />
              )}
            </td>

            {/* Name */}
            <td className="max-w-[140px] border-r border-border/25 px-3 py-2 font-semibold leading-snug">
              {vehicle.name}
            </td>

            {/* Application */}
            <td className="max-w-[160px] border-r border-border/25 px-3 py-2 leading-snug text-foreground/80">
              {displayField(vehicle.application, "Urban logistics")}
            </td>

            {/* Price */}
            <td className="whitespace-nowrap border-r border-border/25 px-3 py-2">
              {displayField(vehicle.price)}
            </td>

            {/* Payload */}
            <td className="whitespace-nowrap border-r border-border/25 px-3 py-2">
              {displayField(vehicle.payload)}
            </td>

            {/* GVW */}
            <td className="whitespace-nowrap border-r border-border/25 px-3 py-2">
              {displayField(vehicle.gvw)}
            </td>

            {/* Passengers */}
            <td className="whitespace-nowrap border-r border-border/25 px-3 py-2">
              {displayField(vehicle.passengers)}
            </td>

            {/* Range */}
            <td className="whitespace-nowrap border-r border-border/25 px-3 py-2">
              {displayField(vehicle.range)}
            </td>

            {/* Trust */}
            <td className="px-3 py-2">
              <div className="font-semibold">{vehicle.trust.score}%</div>
              <div className="text-[10px] text-muted-foreground">{vehicle.trust.label}</div>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
