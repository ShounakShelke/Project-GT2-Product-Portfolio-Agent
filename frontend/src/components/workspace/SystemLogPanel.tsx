import { ChevronDown, Minus, X } from "lucide-react";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useWorkspace, type LogEntry } from "@/lib/workspace-context";
import { cn } from "@/lib/utils";

const sections: Array<{ key: LogEntry["source"]; title: string }> = [
  { key: "execution", title: "Execution Logs" },
  { key: "ingestion", title: "Ingestion Events" },
  { key: "retrieval", title: "Retrieval Logs" },
  { key: "testing", title: "Testing Progress" },
  { key: "diagnostics", title: "Diagnostics" },
  { key: "chat", title: "Chatbot" },
  { key: "portfolio", title: "Portfolio" },
  { key: "api", title: "API" },
];

const levelClass: Record<LogEntry["level"], string> = {
  info: "text-sky-300",
  success: "text-emerald-300",
  warn: "text-amber-300",
  error: "text-rose-300",
};

export function SystemLogPanel() {
  const { logVisible, setLogVisible, logs, testingSteps } = useWorkspace();

  return (
    <aside
      className={cn(
        "fixed bottom-3 left-3 top-20 z-40 flex w-[min(420px,calc(100vw-24px))] flex-col overflow-hidden rounded-[18px]",
        "border border-white/12 bg-neutral-950/72 text-white shadow-[var(--shadow-float)] backdrop-blur-xl",
        "transition-all duration-500 ease-[cubic-bezier(0.16,1,0.3,1)]",
        logVisible ? "translate-x-0 opacity-100" : "pointer-events-none -translate-x-[112%] opacity-0",
      )}
      aria-hidden={!logVisible}
    >
      <header className="flex items-center gap-2 border-b border-white/10 px-3 py-2">
        <div className="flex items-center gap-1.5">
          <button type="button" onClick={() => setLogVisible(false)} className="grid h-3 w-3 place-items-center rounded-full bg-rose-500" aria-label="Close log">
            <X className="h-2 w-2 opacity-0" />
          </button>
          <button type="button" onClick={() => setLogVisible(false)} className="grid h-3 w-3 place-items-center rounded-full bg-amber-400" aria-label="Minimize log">
            <Minus className="h-2 w-2 opacity-0" />
          </button>
          <span className="h-3 w-3 rounded-full bg-emerald-500" />
        </div>
        <div className="flex-1 text-center font-mono text-[11px] text-white/70">product-portfolio-agent.log</div>
        <span className="w-12 text-right font-mono text-[10px] text-emerald-300">LIVE</span>
      </header>

      <ScrollArea className="flex-1">
        <div className="space-y-3 p-3 font-mono text-[12px] leading-relaxed">
          <div className="rounded-lg border border-white/10 bg-white/[0.04] p-3">
            <div className="mb-2 text-[10px] uppercase tracking-wider text-white/44">Testing Timeline</div>
            <ol className="space-y-1">
              {testingSteps.map((step) => (
                <li key={step.label} className="flex items-center justify-between gap-3">
                  <span className="truncate text-white/76">{step.label}</span>
                  <span className={cn(
                    "rounded-full px-2 py-0.5 text-[10px] uppercase",
                    step.status === "done" && "bg-emerald-400/12 text-emerald-300",
                    step.status === "running" && "bg-sky-400/12 text-sky-300",
                    step.status === "error" && "bg-rose-400/12 text-rose-300",
                    step.status === "pending" && "bg-white/8 text-white/42",
                  )}>
                    {step.status}
                  </span>
                </li>
              ))}
            </ol>
          </div>

          {sections.map((section) => {
            const rows = logs.filter((log) => log.source === section.key);
            return (
              <Collapsible key={section.key} defaultOpen={rows.length > 0}>
                <CollapsibleTrigger className="flex w-full items-center justify-between rounded-lg border border-white/10 bg-white/[0.04] px-3 py-2 text-left">
                  <span className="text-[11px] uppercase tracking-wider text-white/62">{section.title}</span>
                  <span className="flex items-center gap-2 text-[10px] text-white/38">
                    {rows.length}
                    <ChevronDown className="h-3.5 w-3.5" />
                  </span>
                </CollapsibleTrigger>
                <CollapsibleContent>
                  <ol className="space-y-2 px-2 py-3">
                    {rows.length === 0 ? (
                      <li className="text-white/30">No events recorded.</li>
                    ) : rows.map((log) => (
                      <li key={log.id} className="grid grid-cols-[62px_58px_1fr] gap-2">
                        <span className="text-white/38">{formatTime(log.timestamp)}</span>
                        <span className={levelClass[log.level]}>[{log.level}]</span>
                        <span className="break-words text-white/78">{log.message}</span>
                      </li>
                    ))}
                  </ol>
                </CollapsibleContent>
              </Collapsible>
            );
          })}
        </div>
      </ScrollArea>

      <footer className="border-t border-white/10 px-3 py-2 text-[10px] text-white/42">
        Secrets, credentials, raw prompts, and provider keys are redacted before display.
      </footer>
    </aside>
  );
}

function formatTime(timestamp: number) {
  return new Date(timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}
