import { X } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";

const sourceColor: Record<string, string> = {
  chat: "text-cyan-300",
  testing: "text-fuchsia-300",
  portfolio: "text-amber-300",
  registry: "text-emerald-300",
  router: "text-sky-300",
  ingestion: "text-orange-300",
  api: "text-violet-300",
  execution: "text-teal-200",
  retrieval: "text-lime-300",
  diagnostics: "text-pink-300",
  "review-queue": "text-yellow-300",
};

const levelTag: Record<string, string> = {
  info: "text-sky-400",
  success: "text-emerald-400",
  warn: "text-yellow-400",
  error: "text-rose-400",
};

const levelBg: Record<string, string> = {
  info: "",
  success: "bg-emerald-500/5",
  warn: "bg-yellow-400/5",
  error: "bg-rose-500/8",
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
        "fixed left-3 top-20 bottom-3 z-40 box-border flex w-[420px] flex-col rounded-[18px] transition-all duration-400 ease-[cubic-bezier(0.32,0.72,0,1)]",
        "border-2 border-white/20 bg-[#0d1117]/92 backdrop-blur-md shadow-[0_24px_64px_-20px_rgba(0,0,0,0.65)]",
        logVisible ? "translate-x-0 opacity-100" : "pointer-events-none -translate-x-[110%] opacity-0",
      )}
      aria-hidden={!logVisible}
    >
      {/* Title bar — macOS style */}
      <header className="flex shrink-0 items-center gap-2 border-b border-white/10 px-3 py-2.5">
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setLogVisible(false)}
            className="h-3 w-3 rounded-full bg-rose-500 transition hover:brightness-125"
            aria-label="Close"
          />
          <button
            type="button"
            onClick={() => setLogVisible(false)}
            className="h-3 w-3 rounded-full bg-amber-400 transition hover:brightness-125"
            aria-label="Minimize"
          />
          <span className="h-3 w-3 rounded-full bg-emerald-500" />
        </div>
        <div className="flex-1 text-center text-[11px] font-medium tracking-wide text-white/60">
          product-portfolio-agent.log
        </div>
        <span className="flex items-center gap-1 text-[10px] font-semibold text-emerald-400">
          <span className="inline-block h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
          LIVE
        </span>
      </header>

      {/* Log body */}
      <ScrollArea className="flex-1 min-h-0">
        <div className="px-0 py-2 font-mono text-[11.5px] leading-[1.6]">
          {/* Boot line */}
          <div className="px-3 py-0.5 text-emerald-400">{"> DRAF system log — live stream"}</div>

          <ol className="mt-1">
            {logs.map((entry) => (
              <li
                key={entry.id}
                className={cn(
                  "grid grid-cols-[56px_52px_74px_1fr] gap-x-1.5 border-b border-white/[0.04] px-3 py-[3px] last:border-0",
                  levelBg[entry.level],
                )}
              >
                {/* Time */}
                <span className="shrink-0 text-white/35">{fmtTime(entry.timestamp)}</span>

                {/* Level badge */}
                <span className={cn("shrink-0 font-bold", levelTag[entry.level])}>
                  [{entry.level.toUpperCase().slice(0, 4)}]
                </span>

                {/* Source */}
                <span className={cn("shrink-0 truncate font-semibold", colorFor(entry.source))}>
                  {entry.source}
                </span>

                {/* Message — wraps naturally, never overflows */}
                <span className="min-w-0 break-words text-white/80">
                  {entry.message}
                </span>
              </li>
            ))}
          </ol>

          {logs.length === 0 && (
            <div className="px-3 py-4 text-white/30 italic">No events yet.</div>
          )}
        </div>
      </ScrollArea>

      <footer className="shrink-0 border-t border-white/10 px-3 py-2 text-[10px] text-white/35">
        Secrets, API keys and raw prompts are never displayed.
      </footer>
    </aside>
  );
}
