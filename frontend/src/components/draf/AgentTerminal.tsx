import {
  Building2,
  Check,
  Circle,
  Download,
  Eye,
  FileText,
  Loader2,
  Pencil,
  Plus,
  Search,
  Trash2,
  X,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { generatePortfolioDocx, generatePortfolioPreview, type PortfolioPreview } from "@/lib/draf-api";

export interface LogLine {
  ts: string;
  msg: string;
  kind?: "info" | "ok" | "warn";
  channel?: "chatbot" | "portfolio" | "system";
}

function logToneClass(line: LogLine) {
  const msg = line.msg.toLowerCase();
  if (line.channel === "portfolio") {
    if (line.kind === "warn" || msg.includes("error") || msg.includes("failed")) return "text-signal-red";
    if (msg.includes("docx") || msg.includes("document") || msg.includes("portfolio")) return "text-purple-300";
    if (msg.includes("backend") || msg.includes("running")) return "text-cyan-300";
    if (msg.includes("ready") || line.kind === "ok") return "text-signal-green";
    return "text-fuchsia-200";
  }
  if (line.channel === "chatbot") {
    if (line.kind === "warn" || msg.includes("error") || msg.includes("failed")) return "text-signal-orange";
    if (msg.includes("search")) return "text-sky-300";
    if (msg.includes("discover") || msg.includes("source")) return "text-yellow-300";
    if (msg.includes("extract") || msg.includes("validat") || msg.includes("normalized")) return "text-signal-green";
    if (msg.includes("answer") || msg.includes("synthesis")) return "text-blue-200";
    if (line.kind === "ok") return "text-signal-green";
    return "text-light-grey";
  }
  if (line.kind === "warn" || msg.includes("error") || msg.includes("failed")) return "text-signal-red";
  if (msg.includes("search")) return "text-sky-300";
  if (msg.includes("discover") || msg.includes("source")) return "text-yellow-300";
  if (msg.includes("extract") || msg.includes("validat") || msg.includes("normalized")) return "text-signal-green";
  if (msg.includes("report") || msg.includes("portfolio") || msg.includes("answer generated")) return "text-purple-300";
  if (line.kind === "ok") return "text-signal-green";
  return "text-light-grey";
}

function slug(value: string) {
  return value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "portfolio";
}

function PortfolioPreviewPanel({ preview }: { preview: PortfolioPreview | null }) {
  if (!preview) return null;

  return (
    <div className="min-h-[220px] overflow-hidden rounded-[8px] border border-white/12 bg-white/[0.04]">
      <div className="border-b border-white/10 px-3 py-3">
        <div className="text-[9px] uppercase text-light-grey/42">Catalogue Preview</div>
        <div className="mt-1 text-sm font-semibold text-white">{preview.oem}</div>
      </div>
      <div className="max-h-[360px] space-y-4 overflow-y-auto p-3">
        {preview.categories.map((group) => (
          <section key={group.category}>
            <div className="mb-2 flex items-center justify-between">
              <h3 className="text-xs font-semibold uppercase text-white/78">{group.category}</h3>
              <span className="text-[10px] text-white/38">{group.vehicles.length} model(s)</span>
            </div>
            <div className="overflow-x-auto rounded-[8px] border border-white/8">
              <table className="w-full min-w-[760px] border-collapse text-left text-[11px]">
                <thead className="bg-white/[0.055] text-white/58">
                  <tr>
                    {["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range", "Trust"].map((label) => (
                      <th key={label} className="px-2 py-2 font-semibold uppercase">
                        {label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {group.vehicles.map((vehicle) => (
                    <tr key={vehicle.name} className="border-t border-white/8 align-top text-white/76">
                      <td className="w-20 px-2 py-2">
                        {vehicle.image.url && vehicle.image.status === "validated" ? (
                          <img src={vehicle.image.url} alt="" className="h-12 w-16 rounded-[4px] object-contain" loading="lazy" />
                        ) : null}
                      </td>
                      <td className="px-2 py-2 font-semibold text-white">{vehicle.name}</td>
                      <td className="px-2 py-2">{vehicle.application}</td>
                      <td className="px-2 py-2">{vehicle.price}</td>
                      <td className="px-2 py-2">{vehicle.payload}</td>
                      <td className="px-2 py-2">{vehicle.gvw}</td>
                      <td className="px-2 py-2">{vehicle.passengers}</td>
                      <td className="px-2 py-2">{vehicle.range}</td>
                      <td className="px-2 py-2">{vehicle.trust.score}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        ))}
        {preview.upcomingModels.length > 0 && (
          <section>
            <h3 className="mb-2 text-xs font-semibold uppercase text-white/78">Upcoming Models</h3>
            <div className="space-y-2">
              {preview.upcomingModels.map((model) => (
                <div key={`${model.name}-${model.source_url}`} className="rounded-[8px] bg-black/28 px-3 py-2 text-xs leading-5 text-white/70">
                  <span className="font-semibold text-white">{model.name}</span> · {model.vehicle_type} · {model.expected_launch}
                </div>
              ))}
            </div>
          </section>
        )}
        <div className="grid gap-2 text-xs leading-5 text-white/58">
          <div>{preview.fleetImplications}</div>
          <div>{preview.procurementImplications}</div>
          <div>{preview.operationalImplications}</div>
          <div>{preview.businessImpact}</div>
        </div>
      </div>
    </div>
  );
}

export function SystemLogTerminal({ logs, running }: { logs: LogLine[]; running: boolean }) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (ref.current) ref.current.scrollTop = ref.current.scrollHeight;
  }, [logs]);

  return (
    <div className="flex h-full flex-col overflow-hidden rounded-[18px] border border-white/10 bg-black font-mono shadow-[0_18px_56px_rgba(0,0,0,0.35)]">
      <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-signal-red/80" />
          <span className="h-2 w-2 rounded-full bg-signal-orange/80" />
          <span className="h-2 w-2 rounded-full bg-signal-green/80" />
        </div>
        <span className="text-[10px] uppercase text-light-grey/62">draf-system.log</span>
        <span className={`text-[10px] ${running ? "text-signal-green" : "text-light-grey/40"}`}>
          {running ? "LIVE" : "IDLE"}
        </span>
      </div>

      <div ref={ref} className="min-h-0 flex-1 overflow-y-auto px-4 py-4 text-[11px] leading-relaxed">
        {logs.length === 0 && (
          <div className="text-light-grey/30">
            <div>[--:--:--]</div>
            <div>DRAF system waiting for query...</div>
          </div>
        )}
        {logs.map((line, index) => {
          const isLast = index === logs.length - 1 && running;
          return (
            <div key={`${line.ts}-${index}`} className="fade-up mb-3">
              <div className="text-grey">[{line.ts}]</div>
              <div className={logToneClass(line)}>
                {line.channel && (
                  <span className="mr-2 text-[9px] uppercase tracking-wider text-white/35">
                    {line.channel}
                  </span>
                )}
                {line.msg}
                {isLast && <span className="cursor-blink" />}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export function PortfolioGenerator({
  onLog,
  onRunningChange,
}: {
  onLog?: (line: LogLine) => void;
  onRunningChange?: (running: boolean) => void;
}) {
  const [oem, setOem] = useState("Ashok Leyland");
  const [columns, setColumns] = useState(["Image", "Name", "Application", "Price", "Payload", "GVW", "Passengers", "Range"]);
  const [newColumn, setNewColumn] = useState("");
  const [editingIndex, setEditingIndex] = useState<number | null>(null);
  const [editingValue, setEditingValue] = useState("");
  const [running, setRunning] = useState(false);
  const [status, setStatus] = useState("Enter an OEM and generate a Word portfolio.");
  const [docUrl, setDocUrl] = useState<string | null>(null);
  const [fileName, setFileName] = useState("portfolio.docx");
  const [preview, setPreview] = useState<PortfolioPreview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (docUrl) URL.revokeObjectURL(docUrl);
    };
  }, [docUrl]);

  const submit = async () => {
    const name = oem.trim();
    if (!name || running) return;
    const pushLog = (msg: string, kind: LogLine["kind"] = "info") =>
      onLog?.({
        ts: new Date().toLocaleTimeString(),
        msg,
        kind,
        channel: "portfolio",
      });
    setRunning(true);
    onRunningChange?.(true);
    setError(null);
    setStatus("Running backend discovery, extraction, and document generation...");
    if (docUrl) URL.revokeObjectURL(docUrl);
    setDocUrl(null);
    setPreview(null);
    pushLog(`Portfolio request queued for ${name}`);
    pushLog("Backend running tiered source recovery and graph-first portfolio intelligence");
    pushLog("Backend process: OEM evidence, government/commercial fallback, image validation, trust scoring");
    let stoppedWithError = false;

    try {
      const previewResult = await generatePortfolioPreview(name, columns);
      setPreview(previewResult);
      const vehicleCount = previewResult.categories.reduce((sum, group) => sum + group.vehicles.length, 0);
      pushLog(`Preview ready: ${previewResult.categories.length} categor${previewResult.categories.length === 1 ? "y" : "ies"}, ${vehicleCount} vehicle(s)`, "ok");
      pushLog(`Backend running /portfolio/docx with ${columns.length} fixed catalogue column(s)`);
      const blob = await generatePortfolioDocx(name, columns);
      const url = URL.createObjectURL(blob);
      const nextName = `${slug(name)}_portfolio.docx`;
      setDocUrl(url);
      setFileName(nextName);
      setStatus("Portfolio document ready.");
      pushLog(`DOCX ready: ${nextName}`, "ok");
    } catch (err) {
      const message = err instanceof Error ? err.message : "Portfolio document failed";
      stoppedWithError = true;
      setError(message);
      setStatus("Document generation failed.");
      pushLog(`Portfolio generation failed: ${message}`, "warn");
    } finally {
      pushLog(stoppedWithError ? "Portfolio backend process stopped with an error" : "Portfolio backend process stopped", stoppedWithError ? "warn" : "ok");
      setRunning(false);
      onRunningChange?.(false);
    }
  };

  const addColumn = () => {
    const value = newColumn.trim();
    if (!value || columns.some((column) => column.toLowerCase() === value.toLowerCase())) return;
    setColumns((current) => [...current, value]);
    setNewColumn("");
  };

  const startEdit = (index: number) => {
    setEditingIndex(index);
    setEditingValue(columns[index]);
  };

  const saveEdit = () => {
    const value = editingValue.trim();
    if (editingIndex === null || !value) return;
    setColumns((current) => current.map((column, index) => (index === editingIndex ? value : column)));
    setEditingIndex(null);
    setEditingValue("");
  };

  const deleteColumn = (index: number) => {
    setColumns((current) => current.filter((_, columnIndex) => columnIndex !== index));
    if (editingIndex === index) {
      setEditingIndex(null);
      setEditingValue("");
    }
  };

  return (
    <div className="flex h-full flex-col overflow-hidden rounded-[18px] border border-white/10 bg-black shadow-[0_18px_56px_rgba(0,0,0,0.35)]">
      <div className="border-b border-white/10 px-4 py-3">
        <div className="flex items-center justify-between">
          <span className="text-[10px] uppercase text-light-grey/62">Portfolio Generator</span>
          <span className={`text-[10px] ${running ? "text-signal-green" : "text-light-grey/40"}`}>
            {running ? "RUNNING" : "READY"}
          </span>
        </div>
        <div className="mt-2 flex items-center gap-2 text-sm font-semibold text-white">
          <FileText className="h-4 w-4 text-white/70" />
          DOCX report workspace
        </div>
      </div>

      <div className="flex min-h-0 flex-1 flex-col p-4">
        <div className="shrink-0 space-y-3">
          <div className="rounded-[8px] border border-white/12 bg-white/[0.04] p-3">
            <label htmlFor="portfolio-oem" className="text-[9px] uppercase text-light-grey/42">
              OEM Name
            </label>
            <div className="mt-2 flex items-center gap-2 rounded-[8px] border border-white/12 bg-black px-3 py-2">
              <Building2 className="h-4 w-4 shrink-0 text-white/42" />
              <input
                id="portfolio-oem"
                value={oem}
                onChange={(event) => setOem(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter") submit();
                }}
                disabled={running}
                className="min-w-0 flex-1 bg-transparent text-sm text-white outline-none placeholder:text-white/32 disabled:opacity-60"
                placeholder="Ashok Leyland"
              />
            </div>
            <button
              type="button"
              onClick={submit}
              disabled={running || !oem.trim() || columns.length === 0}
              className="mt-3 inline-flex h-10 w-full items-center justify-center gap-2 rounded-[8px] bg-white px-3 text-sm font-semibold text-black transition hover:bg-light-grey disabled:cursor-not-allowed disabled:opacity-35"
            >
              {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <Search className="h-4 w-4" />}
              Generate Portfolio
            </button>
          </div>

          <div className="rounded-[8px] border border-white/12 bg-white/[0.04] px-3 py-3">
            <div className="text-[9px] uppercase text-light-grey/42">Document State</div>
            <div className="mt-2 flex items-center gap-2 text-sm font-semibold text-white">
              {running ? (
                <Loader2 className="h-4 w-4 animate-spin text-signal-green" />
              ) : (
                <Circle className="h-4 w-4 text-white/34" />
              )}
              {docUrl ? fileName : running ? "Generating document" : "Waiting"}
            </div>
            <div className="mt-2 text-xs leading-5 text-white/62">{status}</div>
            {error && <div className="mt-2 text-xs leading-5 text-signal-red">{error}</div>}
            {docUrl && (
              <div className="mt-3 grid grid-cols-2 gap-2">
                <a
                  href={docUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex h-9 items-center justify-center gap-2 rounded-[8px] border border-white/12 bg-white/[0.06] text-xs font-semibold text-white transition hover:bg-white/[0.1]"
                >
                  <Eye className="h-4 w-4" />
                  View
                </a>
                <a
                  href={docUrl}
                  download={fileName}
                  className="inline-flex h-9 items-center justify-center gap-2 rounded-[8px] bg-white text-xs font-semibold text-black transition hover:bg-light-grey"
                >
                  <Download className="h-4 w-4" />
                  Download
                </a>
              </div>
            )}
          </div>
        </div>

        <div className="mt-3 min-h-0 flex-1 space-y-3 overflow-y-auto pr-1">
          <PortfolioPreviewPanel preview={preview} />

          <div className="flex min-h-[260px] flex-col rounded-[8px] bg-white/[0.04] p-3">
            <div className="mb-2 text-[9px] uppercase text-light-grey/42">DOCX Column CRUD</div>
            <div className="flex items-center gap-2">
              <input
                value={newColumn}
                onChange={(event) => setNewColumn(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter") addColumn();
                }}
                className="h-9 min-w-0 flex-1 rounded-[8px] border border-white/10 bg-black px-2 text-xs text-white outline-none placeholder:text-white/30"
                placeholder="Add column"
              />
              <button
                type="button"
                onClick={addColumn}
                className="flex h-9 w-9 shrink-0 items-center justify-center rounded-[8px] bg-white text-black transition hover:bg-light-grey"
                aria-label="Add column"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>
            <div className="mt-3 min-h-0 flex-1 space-y-2 overflow-y-auto pr-1">
              {columns.map((label, index) => (
                <div key={`${label}-${index}`} className="grid h-10 grid-cols-[1fr_28px_28px] items-center gap-1 rounded-[8px] border border-white/8 px-2">
                  {editingIndex === index ? (
                    <input
                      value={editingValue}
                      onChange={(event) => setEditingValue(event.target.value)}
                      onKeyDown={(event) => {
                        if (event.key === "Enter") saveEdit();
                        if (event.key === "Escape") setEditingIndex(null);
                      }}
                      className="min-w-0 bg-transparent text-xs text-white outline-none"
                    />
                  ) : (
                    <span className="truncate text-xs text-white/72">{label}</span>
                  )}
                  {editingIndex === index ? (
                    <button type="button" onClick={saveEdit} className="flex h-7 w-7 items-center justify-center rounded-[8px] bg-white text-black" aria-label="Save column">
                      <Check className="h-3.5 w-3.5" />
                    </button>
                  ) : (
                    <button type="button" onClick={() => startEdit(index)} className="flex h-7 w-7 items-center justify-center rounded-[8px] bg-white/[0.06] text-white hover:bg-white/[0.1]" aria-label="Edit column">
                      <Pencil className="h-3.5 w-3.5" />
                    </button>
                  )}
                  {editingIndex === index ? (
                    <button type="button" onClick={() => setEditingIndex(null)} className="flex h-7 w-7 items-center justify-center rounded-[8px] bg-white/[0.06] text-white hover:bg-white/[0.1]" aria-label="Cancel edit">
                      <X className="h-3.5 w-3.5" />
                    </button>
                  ) : (
                    <button type="button" onClick={() => deleteColumn(index)} className="flex h-7 w-7 items-center justify-center rounded-[8px] bg-white/[0.06] text-signal-red hover:bg-white/[0.1]" aria-label="Delete column">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
