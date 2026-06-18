import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Briefcase, Download, FileDown, Loader2, RefreshCw, ShieldCheck, X } from "lucide-react";
import { PolarAngleAxis, PolarGrid, Radar, RadarChart, ResponsiveContainer } from "recharts";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/lib/workspace-context";
import { downloadBlob, fixedPortfolioColumns, getManufacturers, type PortfolioPreview, type PortfolioVehicle } from "@/lib/product-portfolio-api";
import { cn } from "@/lib/utils";

const categoryOrder = ["SCV", "LCV", "ICV", "MCV", "HCV", "Bus", "EV", "Other"];
const tierLabels: Record<number, string> = {
  1: "Tier 1 Official OEM",
  2: "Tier 2 Government",
  3: "Tier 3 Commercial",
  4: "Tier 4 Dealer",
  5: "Tier 5 LLM",
};

export function PortfolioPanel() {
  const { activePanel, setActivePanel, generatePortfolioArtifact, latestArtifact } = useWorkspace();
  const open = activePanel === "portfolio";
  const [oem, setOem] = useState("Tata Motors Commercial Vehicles");
  const [preview, setPreview] = useState<PortfolioPreview | null>(null);
  const [docx, setDocx] = useState<{ blob: Blob; filename: string } | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const manufacturers = useQuery({
    queryKey: ["manufacturers"],
    queryFn: getManufacturers,
  });

  const generate = async () => {
    const name = oem.trim();
    if (!name || running) return;
    setRunning(true);
    setError(null);
    setPreview(null);
    setDocx(null);
    try {
      const result = await generatePortfolioArtifact(name);
      setPreview(result.preview);
      setDocx({ blob: result.blob, filename: result.filename });
      toast.success("Portfolio ready", { description: result.filename });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Portfolio generation failed";
      setError(message);
      toast.error("Portfolio generation failed", { description: message.slice(0, 120) });
    } finally {
      setRunning(false);
    }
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
        "glass-strong fixed bottom-3 right-3 top-20 z-40 flex w-[min(560px,calc(100vw-24px))] flex-col overflow-hidden rounded-[22px] shadow-[var(--shadow-float)]",
        "transition-transform duration-500 ease-[cubic-bezier(0.16,1,0.3,1)]",
        open ? "translate-x-0" : "pointer-events-none translate-x-[116%]",
      )}
      aria-hidden={!open}
    >
      <header className="flex items-center justify-between border-b border-border/70 px-5 py-4">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-full bg-foreground text-background">
            <Briefcase className="h-4 w-4" />
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-sm font-semibold">Portfolio Generator</h2>
            <p className="truncate text-xs text-muted-foreground">Registry-first preview and DOCX export</p>
          </div>
        </div>
        <button type="button" onClick={() => setActivePanel(null)} className="grid h-8 w-8 place-items-center rounded-full hover:bg-foreground/5" aria-label="Close portfolio">
          <X className="h-4 w-4" />
        </button>
      </header>

      <ScrollArea className="flex-1">
        <div className="space-y-5 p-5">
          <section className="rounded-lg border border-border/70 bg-white/45 p-4">
            <div className="grid gap-3 sm:grid-cols-[1fr_auto]">
              <div className="min-w-0">
                <label className="text-xs font-semibold uppercase text-muted-foreground">OEM selector</label>
                <div className="mt-2">
                  <Select value={oem} onValueChange={setOem} disabled={running}>
                    <SelectTrigger className="glass h-10 rounded-lg">
                      <SelectValue placeholder="Select OEM" />
                    </SelectTrigger>
                    <SelectContent>
                      {(manufacturers.data ?? []).map((item) => (
                        <SelectItem key={item.name} value={item.name}>{item.name}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <input
                  value={oem}
                  onChange={(event) => setOem(event.target.value)}
                  disabled={running}
                  className="mt-2 w-full rounded-lg border border-border/70 bg-white/70 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-ring/40"
                  placeholder="Type an OEM name"
                />
              </div>
              <button
                type="button"
                onClick={generate}
                disabled={running || !oem.trim()}
                className="inline-flex h-10 items-center justify-center gap-2 self-end rounded-lg bg-foreground px-4 text-sm font-semibold text-background transition hover:opacity-90 disabled:opacity-40"
              >
                {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileDown className="h-4 w-4" />}
                Generate
              </button>
            </div>
            {running && (
              <div className="mt-4">
                <div className="mb-2 flex items-center justify-between text-xs text-muted-foreground">
                  <span>Backend discovery, preview, and DOCX generation</span>
                  <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                </div>
                <Progress value={66} className="h-1.5" />
              </div>
            )}
            {error && <p className="mt-3 text-xs leading-5 text-destructive">{error}</p>}
          </section>

          {docx && (
            <section className="grid gap-2 rounded-lg border border-emerald-500/25 bg-emerald-500/10 p-4 sm:grid-cols-[1fr_auto]">
              <div>
                <div className="text-xs font-semibold uppercase text-emerald-800">DOCX ready</div>
                <div className="mt-1 truncate text-sm font-semibold">{docx.filename}</div>
              </div>
              <button type="button" onClick={() => downloadBlob(docx.blob, docx.filename)} className="inline-flex h-9 items-center justify-center gap-2 rounded-lg bg-emerald-700 px-3 text-xs font-semibold text-white">
                <Download className="h-4 w-4" />
                Download
              </button>
            </section>
          )}

          {!preview && !running && (
            <section className="rounded-lg border border-dashed border-border/80 bg-white/32 p-6 text-center">
              <ShieldCheck className="mx-auto h-8 w-8 text-muted-foreground" />
              <h3 className="mt-3 text-sm font-semibold">No portfolio preview yet</h3>
              <p className="mt-1 text-xs leading-5 text-muted-foreground">
                Generate a portfolio to view category groups, trust tiers, upcoming models, and export actions.
              </p>
              {latestArtifact?.source === "portfolio" && (
                <p className="mt-3 text-xs text-muted-foreground">Latest portfolio artifact: {latestArtifact.filename}</p>
              )}
            </section>
          )}

          {preview && (
            <>
              <PortfolioSummary preview={preview} />
              <ProcurementRadar preview={preview} />
              <TrustLegend />
              <section className="space-y-4">
                {grouped.map((group) => (
                  <div key={group.category} className="rounded-lg border border-border/70 bg-white/45 p-4">
                    <div className="mb-3 flex items-center justify-between">
                      <h3 className="text-sm font-semibold">{group.category}</h3>
                      <span className="text-xs text-muted-foreground">{group.vehicles.length} models</span>
                    </div>
                    <VehicleTable vehicles={group.vehicles} />
                  </div>
                ))}
              </section>
              {preview.upcomingModels.length > 0 && (
                <section className="rounded-lg border border-border/70 bg-white/45 p-4">
                  <h3 className="text-sm font-semibold">Upcoming Models</h3>
                  <div className="mt-3 space-y-2">
                    {preview.upcomingModels.map((model) => (
                      <div key={`${model.name}-${model.source_url}`} className="rounded-lg bg-white/60 p-3 text-xs leading-5">
                        <div className="font-semibold">{model.name}</div>
                        <div className="text-muted-foreground">{model.vehicle_type} | {model.expected_launch} | Confidence {model.confidence}%</div>
                        <div className="mt-1">{model.description}</div>
                      </div>
                    ))}
                  </div>
                </section>
              )}
            </>
          )}
        </div>
      </ScrollArea>
    </aside>
  );
}

function PortfolioSummary({ preview }: { preview: PortfolioPreview }) {
  const vehicles = preview.categories.reduce((sum, group) => sum + group.vehicles.length, 0);
  return (
    <section className="rounded-lg border border-border/70 bg-white/45 p-4">
      <div className="grid gap-3 sm:grid-cols-3">
        <Metric label="Groups" value={preview.categories.length} />
        <Metric label="Vehicles" value={vehicles} />
        <Metric label="Sources" value={preview.sources.length} />
      </div>
      <div className="mt-4 grid gap-2 text-xs leading-5 text-foreground/78">
        {[preview.fleetImplications, preview.procurementImplications, preview.operationalImplications, preview.businessImpact].filter(Boolean).map((item) => (
          <p key={item}>{item}</p>
        ))}
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-lg bg-white/60 p-3">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="mt-1 text-2xl font-semibold">{value}</div>
    </div>
  );
}

function ProcurementRadar({ preview }: { preview: PortfolioPreview }) {
  const assessments = preview.procurementAssessments;
  const avg = (key: "operationalFitScore" | "commercialFitScore" | "scalabilityScore" | "riskScore") => (
    assessments.length ? Math.round(assessments.reduce((sum, item) => sum + item[key], 0) / assessments.length) : 0
  );
  const trustScores = preview.categories.flatMap((group) => group.vehicles.map((vehicle) => vehicle.trust.score));
  const trustScore = trustScores.length ? Math.round(trustScores.reduce((sum, value) => sum + value, 0) / trustScores.length) : 0;
  const data = [
    { axis: "Operational Fit", value: avg("operationalFitScore") },
    { axis: "Commercial Fit", value: avg("commercialFitScore") },
    { axis: "Scalability", value: avg("scalabilityScore") },
    { axis: "Risk", value: avg("riskScore") },
    { axis: "Trust Score", value: trustScore },
  ];

  return (
    <section className="rounded-lg border border-border/70 bg-white/45 p-4">
      <div className="mb-3 flex items-center justify-between">
        <h3 className="text-sm font-semibold">Procurement Radar</h3>
        {preview.sourceShortfall > 0 && <span className="rounded-full bg-amber-500/15 px-2 py-1 text-xs text-amber-800">Penalty indicators: {preview.sourceShortfall}</span>}
      </div>
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="axis" tick={{ fontSize: 11 }} />
            <Radar dataKey="value" stroke="#1f2937" fill="#1f2937" fillOpacity={0.22} />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </section>
  );
}

function TrustLegend() {
  return (
    <section className="rounded-lg border border-border/70 bg-white/45 p-4">
      <h3 className="text-sm font-semibold">Source Confidence</h3>
      <div className="mt-3 grid gap-2 sm:grid-cols-2">
        {Object.entries(tierLabels).map(([tier, label]) => (
          <div key={tier} className="rounded-lg bg-white/60 px-3 py-2 text-xs">
            <span className="font-semibold">Tier {tier}</span> {label.replace(`Tier ${tier} `, "")}
          </div>
        ))}
      </div>
    </section>
  );
}

function VehicleTable({ vehicles }: { vehicles: PortfolioVehicle[] }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-border/70">
      <table className="w-full min-w-[900px] border-collapse text-left text-xs">
        <thead className="bg-foreground text-background">
          <tr>
            {[...fixedPortfolioColumns, "Trust"].map((column) => (
              <th key={column} className="px-3 py-2 font-semibold">{column}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {vehicles.map((vehicle) => (
            <tr key={`${vehicle.manufacturer}-${vehicle.name}`} className="border-t border-border/60 align-top">
              <td className="w-24 px-3 py-3">
                {vehicle.image.url ? <img src={vehicle.image.url} alt="" className="h-14 w-20 object-contain" loading="lazy" /> : <span className="block h-14 w-20" />}
              </td>
              <td className="px-3 py-3 font-semibold">{vehicle.name}</td>
              <td className="px-3 py-3">{vehicle.application}</td>
              <td className="px-3 py-3">{vehicle.price}</td>
              <td className="px-3 py-3">{vehicle.payload}</td>
              <td className="px-3 py-3">{vehicle.gvw}</td>
              <td className="px-3 py-3">{vehicle.passengers}</td>
              <td className="px-3 py-3">{vehicle.range}</td>
              <td className="px-3 py-3">
                <div className="font-semibold">{vehicle.trust.score}%</div>
                <div className="text-muted-foreground">{vehicle.trust.label}</div>
                <div className="mt-1 flex flex-wrap gap-1">
                  {vehicle.trust.tiers.map((tier) => <span key={tier} className="rounded-full bg-foreground/8 px-1.5 py-0.5">T{tier}</span>)}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
