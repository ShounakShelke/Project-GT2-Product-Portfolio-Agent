import { X, Minus } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";

// Distinct neon-ish colors per source so log lines self-categorize visually.
const sourceColor: Record<string, string> = {
  chat: "text-cyan-300",
  testing: "text-fuchsia-300",
  portfolio: "text-amber-300",
  registry: "text-emerald-300",
  router: "text-sky-300",
  ingestion: "text-orange-300",
  api: "text-violet-300",
  "review-queue": "text-yellow-300",
};

const levelTag: Record<string, string> = {
  info: "text-sky-400",
  success: "text-emerald-400",
  warn: "text-yellow-400",
  error: "text-rose-400",
};

function colorFor(source: string) {
  return sourceColor[source] ?? "text-teal-200";
}

function fmtTime(ts: number) {
  const d = new Date(ts);
  const pad = (n: number) => n.toString().padStart(2, "0");
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

export function SystemLogPanel() {
  const { logVisible, setLogVisible, logs } = useWorkspace();

  return (
    <aside
      className={cn(
        // Non-modal, floats over content. No backdrop so chat & portfolio can stay visible.
        "fixed left-3 top-20 bottom-3 z-40 flex w-[380px] flex-col rounded-[18px] transition-all duration-400 ease-[cubic-bezier(0.32,0.72,0,1)]",
        // Pure transparent surface — terminal feel
        "border border-white/10 bg-black/55 backdrop-blur-md shadow-[0_20px_60px_-20px_rgba(0,0,0,0.5)]",
        logVisible ? "translate-x-0 opacity-100" : "pointer-events-none -translate-x-[110%] opacity-0",
      )}
      aria-hidden={!logVisible}
    >
      {/* macOS-style title bar */}
      <header className="flex items-center gap-2 border-b border-white/10 px-3 py-2">
        <div className="flex items-center gap-1.5">
          <button
            onClick={() => setLogVisible(false)}
            className="h-3 w-3 rounded-full bg-rose-500 transition hover:brightness-110"
            aria-label="Close"
          >
            <X className="m-auto h-2 w-2 text-rose-900 opacity-0 hover:opacity-100" />
          </button>
          <button
            onClick={() => setLogVisible(false)}
            className="h-3 w-3 rounded-full bg-amber-400 transition hover:brightness-110"
            aria-label="Minimize"
          >
            <Minus className="m-auto h-2 w-2 text-amber-900 opacity-0" />
          </button>
          <span className="h-3 w-3 rounded-full bg-emerald-500" />
        </div>
        <div className="flex-1 text-center text-[11px] font-medium tracking-wide text-white/70">
          draf-system.log
        </div>
        <span className="w-12" />
      </header>

      {/* Body */}
      <ScrollArea className="flex-1">
        <div className="px-3 py-3 font-mono text-[12px] leading-relaxed">
          <div className="text-emerald-400">{"> DRAF system log — live stream"}</div>
          <ol className="mt-2 space-y-1">
            {logs.map((l) => (
              <li key={l.id} className="flex gap-2">
                <span className="shrink-0 text-white/40">{fmtTime(l.timestamp)}</span>
                <span className={cn("shrink-0", levelTag[l.level])}>[{l.level.toUpperCase()}]</span>
                <span className={cn("shrink-0 font-semibold", colorFor(l.source))}>
                  {l.source}
                </span>
                <span className="text-white/85">| {l.message}</span>
              </li>
            ))}
          </ol>
        </div>
      </ScrollArea>

      <footer className="border-t border-white/10 px-3 py-2 text-[10px] text-white/40">
        Secrets, API keys and raw prompts are never displayed.
      </footer>
    </aside>
  );
}
