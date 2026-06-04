import { useEffect, useRef } from "react";

export interface LogLine {
  ts: string;
  msg: string;
  kind?: "info" | "ok" | "warn";
}

export function AgentTerminal({ logs, running }: { logs: LogLine[]; running: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (ref.current) ref.current.scrollTop = ref.current.scrollHeight;
  }, [logs]);

  return (
    <div className="flex h-full flex-col bg-black/35 font-mono">
      <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
        <div className="flex items-center gap-2">
          <span className="h-2 w-2 rounded-full bg-trust-red/80" />
          <span className="h-2 w-2 rounded-full bg-trust-orange/80" />
          <span className="h-2 w-2 rounded-full bg-trust-green/80" />
        </div>
        <span className="text-[10px] uppercase tracking-widest text-light-grey/60">
          mac-26i - source console
        </span>
        <span className={`text-[10px] ${running ? "text-trust-green" : "text-light-grey/40"}`}>
          {running ? "LIVE" : "IDLE"}
        </span>
      </div>
      <div ref={ref} className="flex-1 overflow-y-auto px-4 py-4 text-[11px] leading-relaxed">
        {logs.length === 0 && (
          <div className="text-light-grey/30">
            <div>// awaiting query...</div>
            <div>// product research agent ready</div>
          </div>
        )}
        {logs.map((l, i) => {
          const isLast = i === logs.length - 1 && running;
          return (
            <div key={i} className="fade-up mb-1">
              <span className="text-grey">[{l.ts}]</span>{" "}
              <span
                className={
                  l.kind === "ok"
                    ? "text-trust-green"
                    : l.kind === "warn"
                    ? "text-trust-orange"
                    : "text-light-grey"
                }
              >
                {l.msg}
                {isLast && <span className="cursor-blink" />}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
