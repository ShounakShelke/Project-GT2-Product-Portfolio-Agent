import { Check, Circle, Loader2 } from "lucide-react";
import { useEffect, useRef } from "react";
import type { AgentReport } from "./ReportView";

export interface LogLine {
  ts: string;
  msg: string;
  kind?: "info" | "ok" | "warn";
}

export const AGENT_WORKFLOW = [
  { agent: "Query Router", phase: "Analysis", task: "Analyzing query" },
  { agent: "Planner Agent", phase: "Planning", task: "Planning research strategy" },
  { agent: "Discovery Agent", phase: "Discovery", task: "Searching official sources" },
  { agent: "Discovery Agent", phase: "Discovery", task: "Discovering product pages" },
  { agent: "Web Reader", phase: "Reading", task: "Reading webpages" },
  { agent: "PDF Reader", phase: "Reading", task: "Reading brochures/PDFs" },
  { agent: "Extraction Agent", phase: "Extraction", task: "Extracting facts" },
  { agent: "Validation Agent", phase: "Validation", task: "Cross-validating evidence" },
  { agent: "Knowledge Agent", phase: "Knowledge", task: "Updating knowledge graph" },
  { agent: "Retrieval Agent", phase: "Retrieval", task: "Assembling hybrid context" },
  { agent: "Report Agent", phase: "Generation", task: "Generating answer" },
  { agent: "Trust Engine", phase: "Trust", task: "Calculating trust score" },
  { agent: "Research Agent", phase: "Complete", task: "Research complete" },
] as const;

function trustStatus(score: number) {
  if (score >= 71) return "TRUSTED";
  if (score >= 50) return "SOMEHOW TRUSTED";
  return "NOT TRUSTED";
}

function trustColor(score: number) {
  if (score >= 71) return "text-trust-green";
  if (score >= 50) return "text-trust-orange";
  return "text-trust-red";
}

function extractNumber(logs: LogLine[], pattern: RegExp) {
  for (const log of [...logs].reverse()) {
    const match = log.msg.match(pattern);
    if (match?.[1]) return Number(match[1]);
  }
  return 0;
}

function latestReadSource(logs: LogLine[]) {
  const read = [...logs].reverse().find((log) => log.msg.startsWith("Read "));
  return read?.msg.replace(/^Read\s+[^:]+:\s*/, "") ?? "Waiting for source activity";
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
          <span className="h-2 w-2 rounded-full bg-trust-red/80" />
          <span className="h-2 w-2 rounded-full bg-trust-orange/80" />
          <span className="h-2 w-2 rounded-full bg-trust-green/80" />
        </div>
        <span className="text-[10px] uppercase text-light-grey/62">draf-system.log</span>
        <span className={`text-[10px] ${running ? "text-trust-green" : "text-light-grey/40"}`}>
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
              <div
                className={
                  line.kind === "ok"
                    ? "text-trust-green"
                    : line.kind === "warn"
                    ? "text-trust-orange"
                    : "text-light-grey"
                }
              >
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

function Metric({ label, value, tone }: { label: string; value: string | number; tone?: string }) {
  return (
    <div className="rounded-[8px] bg-white/[0.04] px-3 py-2">
      <div className="text-[9px] uppercase text-light-grey/42">{label}</div>
      <div className={`mt-1 truncate text-sm font-semibold ${tone ?? "text-white/86"}`}>{value}</div>
    </div>
  );
}

export function DrafOpsConsole({
  currentQuery,
  logs,
  running,
  activeStep,
  report,
}: {
  currentQuery: string;
  logs: LogLine[];
  running: boolean;
  activeStep: number;
  report?: AgentReport | null;
}) {
  const current = AGENT_WORKFLOW[Math.min(activeStep, AGENT_WORKFLOW.length - 1)];
  const sourcesProcessed = report?.sources.length ?? extractNumber(logs, /Discovered\s+(\d+)/i);
  const pagesRead = logs.filter((log) => log.msg.startsWith("Read ")).length;
  const productRecords = extractNumber(logs, /Extracted\s+(\d+)/i);
  const factsExtracted = report?.trust.evidenceCount ?? productRecords;
  const confidence = report?.trust.score ?? Math.min(70, Math.max(5, activeStep * 8));
  const activeSource = latestReadSource(logs);
  const status = report?.trust.status?.replaceAll("_", " ") ?? trustStatus(confidence);

  return (
    <div className="flex h-full flex-col overflow-hidden rounded-[18px] border border-white/10 bg-black font-mono shadow-[0_18px_56px_rgba(0,0,0,0.35)]">
      <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
        <span className="text-[10px] uppercase text-light-grey/62">DRAF Ops Console</span>
        <span className={`text-[10px] ${running ? "text-trust-green" : "text-light-grey/40"}`}>
          {running ? "ACTIVE" : "STANDBY"}
        </span>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto p-4">
        <div className="rounded-[8px] border border-trust-green/25 bg-trust-green/8 px-3 py-3">
          <div className="text-[9px] uppercase text-trust-green/80">Agent State</div>
          <div className="mt-1 flex items-center gap-2 text-sm font-semibold text-white">
            {running ? (
              <Loader2 className="h-4 w-4 animate-spin text-trust-green" />
            ) : (
              <Circle className="h-4 w-4 text-white/34" />
            )}
            {running ? current.agent : "Ready"}
          </div>
          <div className="mt-1 text-[11px] text-light-grey/58">{running ? current.task : "Awaiting research task"}</div>
        </div>

        <div className="mt-3 rounded-[8px] bg-white/[0.04] px-3 py-3">
          <div className="text-[9px] uppercase text-light-grey/42">Current Query</div>
          <div className="mt-1 text-xs leading-5 text-white/82">{currentQuery || "No active query"}</div>
        </div>

        <div className="mt-3 grid grid-cols-2 gap-2">
          <Metric label="Current Phase" value={running ? current.phase : report ? "Complete" : "Idle"} />
          <Metric label="Sources Processed" value={sourcesProcessed} />
          <Metric label="Pages Read" value={pagesRead} />
          <Metric label="Facts Extracted" value={factsExtracted} />
          <Metric label="Current Confidence" value={`${confidence}%`} tone={trustColor(confidence)} />
          <Metric label="Trust Projection" value={status} tone={trustColor(confidence)} />
        </div>

        <div className="mt-3 rounded-[8px] bg-white/[0.04] px-3 py-3">
          <div className="text-[9px] uppercase text-light-grey/42">Active Source</div>
          <div className="mt-1 text-xs leading-5 text-white/72">{activeSource}</div>
        </div>

        <div className="mt-4">
          <div className="mb-2 text-[10px] uppercase text-light-grey/50">Research Progress</div>
          <ol className="space-y-1.5">
            {AGENT_WORKFLOW.map((step, index) => {
              const done = index < activeStep || (!running && report && index <= activeStep);
              const active = running && index === activeStep;
              return (
                <li
                  key={`${step.agent}-${step.task}`}
                  className={`grid grid-cols-[18px_1fr] gap-2 rounded-[8px] px-2 py-1.5 ${
                    active
                      ? "bg-white/[0.08] text-white"
                      : done
                      ? "text-light-grey/72"
                      : "text-white/28"
                  }`}
                >
                  <span className="mt-0.5 flex h-4 w-4 items-center justify-center">
                    {done && !active ? (
                      <Check className="h-3.5 w-3.5 text-trust-green" />
                    ) : active ? (
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-trust-green" />
                    ) : (
                      <Circle className="h-2.5 w-2.5" />
                    )}
                  </span>
                  <span className="min-w-0">
                    <span className={`block truncate text-[10px] ${active ? "text-trust-green" : ""}`}>
                      {step.phase}
                    </span>
                    <span className="block truncate text-[9px] text-current/70">{step.task}</span>
                  </span>
                </li>
              );
            })}
          </ol>
        </div>
      </div>
    </div>
  );
}
