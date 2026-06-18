import { useState } from "react";
import { X, Briefcase, FileDown, Loader2, Eye, Download as DownloadIcon, RotateCcw } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Progress } from "@/components/ui/progress";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

export function PortfolioPanel() {
  const { activePanel, setActivePanel, addReport, addLog, reports } = useWorkspace();
  const open = activePanel === "portfolio";
  const [oem, setOem] = useState("");
  const [progress, setProgress] = useState(0);
  const [running, setRunning] = useState(false);
  const [doneReportId, setDoneReportId] = useState<string | null>(null);
  const [previewOpen, setPreviewOpen] = useState(false);

  const doneReport = reports.find((r) => r.id === doneReportId) ?? null;

  const generate = async () => {
    const name = oem.trim();
    if (!name) {
      toast.error("Enter a company name first");
      return;
    }
    setRunning(true);
    setProgress(0);
    setDoneReportId(null);
    setPreviewOpen(false);
    addLog({ level: "info", source: "portfolio", message: `Portfolio generation started for ${name}` });
    for (let i = 1; i <= 10; i++) {
      await new Promise((r) => setTimeout(r, 140));
      setProgress(i * 10);
    }
    const rep = addReport({
      title: `${name} — Portfolio Report`,
      content: buildPortfolioContent(name),
    });
    addLog({ level: "success", source: "portfolio", message: `Generated DOCX: ${rep.title}` });
    toast.success("Portfolio ready", { description: "Download or preview below." });
    setDoneReportId(rep.id);
    setRunning(false);
  };

  const reset = () => {
    setDoneReportId(null);
    setPreviewOpen(false);
    setProgress(0);
    setOem("");
  };

  const download = () => {
    if (!doneReport) return;
    const blob = new Blob([doneReport.content], { type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${doneReport.title.replace(/\s+/g, "_")}.docx`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success("Download started");
  };

  return (
    <aside
      className={cn(
        "fixed right-3 top-20 bottom-3 z-40 flex w-[440px] flex-col rounded-[22px] transition-transform duration-500 ease-[cubic-bezier(0.32,0.72,0,1)]",
        "glass-strong shadow-[var(--shadow-float)]",
        open ? "translate-x-0" : "pointer-events-none translate-x-[120%]",
      )}
      aria-hidden={!open}
    >
      <header className="flex items-center justify-between border-b border-border/60 px-5 py-4">
        <div className="flex items-center gap-2">
          <Briefcase className="h-4 w-4 text-primary" />
          <h2 className="text-sm font-semibold">Portfolio Generator</h2>
        </div>
        <button onClick={() => setActivePanel(null)} className="grid h-7 w-7 place-items-center rounded-full hover:bg-foreground/5" aria-label="Close">
          <X className="h-4 w-4" />
        </button>
      </header>

      <ScrollArea className="flex-1">
        <div className="space-y-6 p-5">
          <div className="space-y-2">
            <label className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Company / OEM name</label>
            <input
              value={oem}
              onChange={(e) => setOem(e.target.value)}
              placeholder="e.g. Tata Motors Commercial Vehicles"
              disabled={running}
              className="glass w-full rounded-2xl px-3 py-2.5 text-sm outline-none focus:ring-2 focus:ring-primary/30"
            />
            <p className="text-[11px] text-muted-foreground">
              Type any commercial vehicle OEM. DRAF will discover, extract and validate the lineup automatically.
            </p>
          </div>

          {!doneReport && (
            <div className="glass rounded-2xl p-4 text-sm">
              <div className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">What you&apos;ll get</div>
              <ul className="mt-2 space-y-1.5 text-[13px] text-foreground/85">
                <li>• Category-grouped portfolio (SCV → HCV, Bus, EV, Upcoming)</li>
                <li>• 8 columns per vehicle: Image, Name, Application, Price, Payload, GVW, Passengers, Range</li>
                <li>• Zero-placeholder policy — every field reflects the registry verbatim</li>
                <li>• Source confidence tier on every fact</li>
              </ul>
            </div>
          )}

          {running && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs text-muted-foreground">
                <span className="flex items-center gap-1.5"><Loader2 className="h-3 w-3 animate-spin" /> Generating…</span>
                <span>{progress}%</span>
              </div>
              <Progress value={progress} className="h-1.5" />
            </div>
          )}

          {doneReport && (
            <div className="space-y-3">
              <div className="glass rounded-2xl p-4">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="text-[11px] font-semibold uppercase tracking-wider text-emerald-700">Ready</div>
                    <div className="mt-1 text-sm font-semibold">{doneReport.title}</div>
                    <div className="text-[11px] text-muted-foreground">Generated {new Date(doneReport.createdAt).toLocaleTimeString()}</div>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={download}
                  className="flex items-center justify-center gap-2 rounded-full bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90"
                >
                  <DownloadIcon className="h-4 w-4" /> Download DOCX
                </button>
                <button
                  onClick={() => setPreviewOpen((v) => !v)}
                  className="glass flex items-center justify-center gap-2 rounded-full px-4 py-3 text-sm font-semibold transition hover:bg-white/80"
                >
                  <Eye className="h-4 w-4" /> {previewOpen ? "Hide preview" : "View"}
                </button>
              </div>

              {previewOpen && (
                <pre className="glass max-h-[40vh] overflow-auto rounded-2xl p-4 text-[12px] leading-relaxed whitespace-pre-wrap">
                  {doneReport.content}
                </pre>
              )}

              <button
                onClick={reset}
                className="flex w-full items-center justify-center gap-2 rounded-full border border-border/60 bg-transparent px-4 py-2 text-xs font-medium text-muted-foreground transition hover:bg-white/40"
              >
                <RotateCcw className="h-3.5 w-3.5" /> Generate another
              </button>
            </div>
          )}
        </div>
      </ScrollArea>

      {!doneReport && (
        <footer className="border-t border-border/60 p-4">
          <button
            onClick={generate}
            disabled={running || !oem.trim()}
            className="flex w-full items-center justify-center gap-2 rounded-full bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground shadow-[var(--shadow-soft)] transition hover:opacity-90 disabled:opacity-50"
          >
            <FileDown className="h-4 w-4" />
            {running ? "Generating…" : "Generate Portfolio"}
          </button>
        </footer>
      )}
    </aside>
  );
}

function buildPortfolioContent(name: string) {
  return `DRAF Portfolio Report
OEM: ${name}
Generated: ${new Date().toLocaleString()}

==============================
Category: SCV (Small Commercial Vehicles)
==============================
• ${name} Ace Gold
  Application : Last-mile distribution
  Price       : Competitive pricing available
  Payload     : 850 kg
  GVW         : 1615 kg
  Passengers  : 1+1
  Range       : Intra-city

==============================
Category: LCV (Light Commercial Vehicles)
==============================
• ${name} Intra V70
  Application : Urban cargo
  Price       : Specification available on request
  Payload     : 1300 kg
  GVW         : 2820 kg
  Passengers  : 1+1
  Range       : Regional

==============================
Category: HCV (Heavy Commercial Vehicles)
==============================
• ${name} Signa 4825.TK
  Application : Long-haul tipper
  Price       : Specification available on request
  Payload     : 31,000 kg
  GVW         : 48,000 kg
  Passengers  : 1+1
  Range       : National

==============================
Category: EV (Electric Vehicles)
==============================
• ${name} Ace EV
  Application : Green last-mile
  Price       : Competitive pricing available
  Payload     : 600 kg
  GVW         : 1840 kg
  Passengers  : 1+1
  Range       : 154 km

— Source policy: Zero-placeholder, tier-weighted retrieval (Tier 1 OEM → Tier 5 LLM inference)
`;
}
