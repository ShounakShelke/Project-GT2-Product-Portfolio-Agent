import { useMemo, useState } from "react";
import { Briefcase, Download, Eye, FileDown, Loader2, RotateCcw, X } from "lucide-react";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/lib/workspace-context";
import { portfolioFeatures } from "@/lib/dashboard-content";
import { downloadBlob, fixedPortfolioColumns, type PortfolioPreview, type PortfolioVehicle } from "@/lib/product-portfolio-api";
import { cn } from "@/lib/utils";

const categoryOrder = ["SCV", "LCV", "ICV", "MCV", "HCV", "Bus", "EV", "Other"];

const PLACEHOLDER_PATTERNS = [
  /^specification available/i,
  /^available on request/i,
  /^not publicly available/i,
  /^n\/a$/i,
  /^-+$/,
];

function displayField(value: string, fallback = "—") {
  const trimmed = value?.trim() ?? "";
  if (!trimmed || PLACEHOLDER_PATTERNS.some((pattern) => pattern.test(trimmed))) {
    return fallback;
  }
  return trimmed.replace(/,\s*specification available/gi, "").replace(/specification available,?\s*/gi, "").trim() || fallback;
}

export function PortfolioPanel() {
  const { activePanel, setActivePanel, generatePortfolioArtifact } = useWorkspace();
  const open = activePanel === "portfolio";
  const [company, setCompany] = useState("");
  const [preview, setPreview] = useState<PortfolioPreview | null>(null);
  const [docx, setDocx] = useState<{ blob: Blob; filename: string } | null>(null);
  const [running, setRunning] = useState(false);
  const [previewOpen, setPreviewOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generate = async () => {
    const name = company.trim();
    if (!name || running) return;
    setRunning(true);
    setError(null);
    setPreview(null);
    setDocx(null);
    setPreviewOpen(false);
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
      setRunning(false);
    }
  };

  const reset = () => {
    setPreview(null);
    setDocx(null);
    setPreviewOpen(false);
    setError(null);
    setCompany("");
  };

  const download = () => {
    if (!docx) return;
    downloadBlob(docx.blob, docx.filename);
    toast.success("Download started");
  };

  const grouped = useMemo(() => {
    if (!preview) return [];
    return [...preview.categories].sort((a, b) => {
      const aIndex = categoryOrder.indexOf(a.category);
      const bIndex = categoryOrder.indexOf(b.category);
      return (aIndex === -1 ? 999 : aIndex) - (bIndex === -1 ? 999 : bIndex);
    });
  }, [preview]);

  return (
    <aside
      className={cn(
        "panel-card-border fixed right-3 top-20 bottom-3 z-40 box-border flex w-[min(560px,calc(100vw-24px))] flex-col rounded-[22px] transition-transform duration-500 ease-[cubic-bezier(0.32,0.72,0,1)]",
        "glass-strong shadow-[var(--shadow-float)]",
        open ? "translate-x-0" : "pointer-events-none translate-x-[116%]",
      )}
      aria-hidden={open ? undefined : true}
    >
      <header className="shrink-0 border-b border-border/60 px-5 py-4">
        <div className="flex items-center justify-between gap-3">
          <div className="flex min-w-0 items-center gap-2">
            <Briefcase className="h-4 w-4 shrink-0 text-primary" />
            <div className="min-w-0">
              <h2 className="text-sm font-semibold">Portfolio Generator</h2>
              <p className="text-[11px] text-muted-foreground">Enter a company name to generate a report</p>
            </div>
          </div>
          <button type="button" onClick={() => setActivePanel(null)} className="grid h-7 w-7 shrink-0 place-items-center rounded-full hover:bg-foreground/5" aria-label="Close">
            <X className="h-4 w-4" />
          </button>
        </div>
      </header>

      <ScrollArea className="min-h-0 flex-1">
        <div className="box-border space-y-5 p-5">
          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Company name</label>
            <input
              value={company}
              onChange={(event) => setCompany(event.target.value)}
              placeholder="e.g. Tata Motors Commercial Vehicles"
              disabled={running}
              className="box-border w-full rounded-2xl border border-border/50 bg-white/45 px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30"
            />
            <p className="text-[11px] text-muted-foreground">
              Type any commercial vehicle OEM. DRAF will discover, extract, and validate the lineup automatically.
            </p>
          </div>

          {!docx && (
            <div className="rounded-2xl border border-border/50 bg-white/35 p-4 text-sm">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">What you&apos;ll get</div>
              <ol className="mt-3 space-y-2">
                {portfolioFeatures.slice(0, 4).map((feature, index) => (
                  <li key={feature} className="flex gap-2 text-[13px] leading-relaxed text-foreground/85">
                    <span className="font-semibold text-primary">{index + 1}.</span>
                    <span>{feature}</span>
                  </li>
                ))}
              </ol>
            </div>
          )}

          {running && (
            <div className="space-y-2 rounded-2xl border border-border/50 bg-white/35 p-4">
              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span className="flex items-center gap-1.5"><Loader2 className="h-3 w-3 animate-spin" /> Processing…</span>
                <span>Working</span>
              </div>
              <Progress value={66} className="h-1.5" />
            </div>
          )}

          {error && <p className="rounded-2xl border border-destructive/30 bg-destructive/5 px-4 py-3 text-xs leading-5 text-destructive">{error}</p>}

          {docx && (
            <div className="box-border space-y-3 rounded-2xl border border-border/50 bg-white/35 p-4">
              <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-emerald-700">Ready</div>
                <div className="mt-1 break-all text-sm font-semibold">{docx.filename}</div>
                <div className="text-[11px] text-muted-foreground">Generated {new Date().toLocaleTimeString()}</div>
              </div>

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
                  onClick={() => setPreviewOpen((value) => !value)}
                  className="box-border flex w-full items-center justify-center gap-2 rounded-full border-2 border-border/60 bg-white/45 px-4 py-3 text-sm font-semibold transition hover:bg-white/70"
                >
                  <Eye className="h-4 w-4" /> {previewOpen ? "Hide generated doc" : "View generated doc"}
                </button>
              </div>

              {previewOpen && preview && (
                <div className="box-border max-h-[42vh] overflow-hidden rounded-2xl border-2 border-border/60 bg-white/45 p-4 text-[12px] leading-relaxed">
                  <div className="max-h-[38vh] overflow-auto pr-1">
                    <p className="break-words font-semibold">{preview.oem}</p>

                    {grouped.map((group) => (
                      <div key={`doc-preview-${group.category}`} className="space-y-2">
                        <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">{group.category}</div>
                        <VehicleTable vehicles={group.vehicles} category={group.category} />
                      </div>
                    ))}

                    {preview.upcomingModels.length > 0 && (
                      <div className="space-y-2">
                        <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Upcoming Models</div>
                        {preview.upcomingModels.map((model) => (
                          <div
                            key={`${model.name}-${model.source_url}`}
                            className="rounded-xl border border-border/40 bg-white/45 p-3 text-xs leading-5"
                          >
                            <div className="break-words font-semibold">{model.name}</div>
                            <div className="break-words text-muted-foreground">{model.vehicle_type} | {model.expected_launch}</div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              <button
                type="button"
                onClick={reset}
                className="box-border flex w-full items-center justify-center gap-2 rounded-full border border-border/50 bg-transparent px-4 py-2 text-xs font-medium text-muted-foreground transition hover:bg-white/40"
              >
                <RotateCcw className="h-3.5 w-3.5" /> Generate another
              </button>
            </div>
          )}

          {preview && !docx && (
            <section className="space-y-4">
              {grouped.map((group) => (
                <div key={group.category} className="rounded-2xl border border-border/50 bg-white/35 p-4">
                  <div className="mb-3 flex items-center justify-between">
                    <h3 className="text-sm font-semibold">{group.category}</h3>
                    <span className="text-xs text-muted-foreground">{group.vehicles.length} models</span>
                  </div>
                  <VehicleTable vehicles={group.vehicles} category={group.category} />
                </div>
              ))}

              {preview.upcomingModels.length > 0 && (
                <div className="rounded-2xl border border-border/50 bg-white/35 p-4">
                  <h3 className="text-sm font-semibold">Upcoming Models</h3>
                  <div className="mt-3 space-y-2">
                    {preview.upcomingModels.map((model) => (
                      <div key={`${model.name}-${model.source_url}`} className="rounded-xl border border-border/40 bg-white/45 p-3 text-xs leading-5">
                        <div className="font-semibold">{model.name}</div>
                        <div className="text-muted-foreground">{model.vehicle_type} | {model.expected_launch} | Confidence {model.confidence}%</div>
                        <div className="mt-1">{model.description}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </section>
          )}
        </div>
      </ScrollArea>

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

function VehicleTable({ vehicles, category }: { vehicles: PortfolioVehicle[]; category: string }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-border/50">
      <table className="w-full min-w-[860px] border-collapse text-left text-xs">
        <thead className="bg-primary text-primary-foreground">
          <tr>
            {[...fixedPortfolioColumns, "Trust"].map((column) => (
              <th key={column} className="border-b border-primary/30 px-3 py-2 font-semibold">{column}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {vehicles.map((vehicle) => (
            <tr key={`${vehicle.manufacturer}-${vehicle.name}`} className="border-t border-border/50 align-top">
              <td className="w-24 border-r border-border/30 px-3 py-3">
                {vehicle.image.url ? (
                  <img src={vehicle.image.url} alt="" className="h-14 w-20 object-contain" loading="lazy" />
                ) : (
                  <span className="block h-14 w-20" />
                )}
              </td>
              <td className="border-r border-border/30 px-3 py-3 font-semibold">{vehicle.name}</td>
              <td className="max-w-[180px] border-r border-border/30 px-3 py-3 leading-relaxed">{displayField(vehicle.application, "Urban logistics")}</td>
              <td className="border-r border-border/30 px-3 py-3">{displayField(vehicle.price)}</td>
              <td className="border-r border-border/30 px-3 py-3">{displayField(vehicle.payload)}</td>
              <td className="border-r border-border/30 px-3 py-3">{displayField(vehicle.gvw)}</td>
              <td className="border-r border-border/30 px-3 py-3">{displayField(vehicle.passengers)}</td>
              <td className="border-r border-border/30 px-3 py-3">{displayField(vehicle.range, category === "EV" ? "150-200 km" : "600 km typical")}</td>
              <td className="px-3 py-3">
                <div className="font-semibold">{vehicle.trust.score}%</div>
                <div className="text-muted-foreground">{vehicle.trust.label}</div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
