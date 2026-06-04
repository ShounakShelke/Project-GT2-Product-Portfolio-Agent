import { useEffect, useRef, useState } from "react";
import { ArrowUp, Search } from "lucide-react";
import { AgentTerminal, type LogLine } from "./AgentTerminal";
import { MacCrestLogo } from "./MacCrestLogo";
import { WorkflowPanel, WORKFLOW_STEPS } from "./WorkflowPanel";
import { ReportView, type AgentReport } from "./ReportView";
import { findScenario } from "./mockData";

interface Message {
  id: string;
  role: "user" | "agent";
  text?: string;
  report?: AgentReport;
}

function SearchBox({
  mode,
  input,
  running,
  onInputChange,
  onSubmit,
}: {
  mode: "hero" | "dock";
  input: string;
  running: boolean;
  onInputChange: (value: string) => void;
  onSubmit: (query: string) => void;
}) {
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(input);
      }}
      className={`mx-auto flex w-full items-center gap-3 border border-white/12 bg-white/[0.04] shadow-[0_18px_60px_rgba(0,0,0,0.42)] backdrop-blur-xl transition focus-within:border-white/35 focus-within:bg-white/[0.07] ${
        mode === "hero"
          ? "max-w-3xl rounded-[30px] px-5 py-4"
          : "max-w-3xl rounded-[24px] px-4 py-3"
      }`}
    >
      <Search className="h-5 w-5 shrink-0 text-white/50" />
      <input
        value={input}
        onChange={(e) => onInputChange(e.target.value)}
        disabled={running}
        autoComplete="off"
        spellCheck={false}
        placeholder="Ask a product intelligence question..."
        className="min-w-0 flex-1 bg-transparent text-[15px] text-white outline-none placeholder:text-white/38 disabled:opacity-60"
      />
      <button
        type="submit"
        disabled={running || !input.trim()}
        aria-label="Submit query"
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-white/20 bg-white text-black transition hover:bg-light-grey disabled:cursor-not-allowed disabled:opacity-30"
      >
        <ArrowUp className="h-4 w-4" />
      </button>
    </form>
  );
}

function ts() {
  const d = new Date();
  return [d.getHours(), d.getMinutes(), d.getSeconds()]
    .map((n) => String(n).padStart(2, "0"))
    .join(":");
}

export function MacWorkstation() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [logs, setLogs] = useState<LogLine[]>([]);
  const [activeStep, setActiveStep] = useState(0);
  const [running, setRunning] = useState(false);
  const convoRef = useRef<HTMLDivElement>(null);
  const timers = useRef<ReturnType<typeof setTimeout>[]>([]);

  useEffect(() => () => timers.current.forEach(clearTimeout), []);
  useEffect(() => {
    if (!convoRef.current) return;
    const latest = messages[messages.length - 1];
    convoRef.current.scrollTop = latest?.role === "agent" ? 0 : convoRef.current.scrollHeight;
  }, [messages]);

  const submit = (q: string) => {
    if (!q.trim() || running) return;
    const scenario = findScenario(q);
    const userMsg: Message = { id: crypto.randomUUID(), role: "user", text: q };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setLogs([{ ts: ts(), msg: `> ${q}`, kind: "info" }]);
    setActiveStep(0);
    setRunning(true);

    timers.current.forEach(clearTimeout);
    timers.current = [];

    let acc = 0;
    scenario.steps.forEach((step, i) => {
      acc += step.delay;
      timers.current.push(
        setTimeout(() => {
          setLogs((l) => [...l, { ts: ts(), msg: step.msg, kind: step.kind }]);
          const stepIdx = Math.min(
            WORKFLOW_STEPS.length - 1,
            Math.floor(((i + 1) / scenario.steps.length) * WORKFLOW_STEPS.length),
          );
          setActiveStep(stepIdx);
        }, acc),
      );
    });

    timers.current.push(
      setTimeout(() => {
        setActiveStep(WORKFLOW_STEPS.length);
        setRunning(false);
        setMessages((m) => [
          ...m,
          { id: crypto.randomUUID(), role: "agent", report: scenario.report },
        ]);
      }, acc + 500),
    );
  };

  return (
    <div className="relative h-screen overflow-hidden bg-pure-black text-white">
      <header className="fixed inset-x-0 top-0 z-40 px-4 pt-4">
        <div className="mx-auto flex max-w-[1560px] items-center justify-between gap-4 rounded-[24px] border border-white/12 bg-black/82 px-4 py-3 shadow-[0_20px_70px_rgba(0,0,0,0.55)] backdrop-blur-2xl">
          <div className="flex min-w-0 items-center gap-3">
            <MacCrestLogo className="h-11 w-20 shrink-0" />
            <div className="min-w-0">
              <div className="truncate text-xl font-semibold leading-tight">Project MAC</div>
              <div className="truncate text-xs font-medium text-white/45">Multi-Agent Cognition</div>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-2 sm:gap-3">
            <div className="max-w-[132px] text-right text-[10px] leading-tight text-white/55 sm:max-w-none sm:text-xs">
              <span>Developed by</span>
              <span className="block truncate font-semibold text-white/82">Shounak Shelke</span>
            </div>
          </div>
        </div>
      </header>

      <main className="grid h-full min-h-0 grid-cols-1 gap-3 overflow-hidden px-4 pb-4 pt-[92px] lg:grid-cols-[24%_1fr_24%]">
        <aside className="hidden min-h-0 overflow-hidden rounded-[24px] border border-white/10 bg-off-black/88 shadow-[0_18px_56px_rgba(0,0,0,0.35)] lg:block">
          <AgentTerminal logs={logs} running={running} />
        </aside>

        <section className="flex min-h-0 flex-col overflow-hidden rounded-[28px] border border-white/12 bg-black shadow-[0_22px_70px_rgba(0,0,0,0.42)]">
          <div ref={convoRef} className="min-h-0 flex-1 overflow-y-auto px-4 py-5 md:px-7">
            {messages.length === 0 ? (
              <div className="mx-auto flex h-full max-w-4xl flex-col items-center justify-center text-center">
                <p className="max-w-2xl text-xl font-semibold leading-8 text-white md:text-2xl">
                  I am your research agent for OEM portfolios, vehicle specs, brochures,
                  comparisons, and trust-scored product reports.
                </p>
                <div className="mt-9 w-full">
                  <SearchBox
                    mode="hero"
                    input={input}
                    running={running}
                    onInputChange={setInput}
                    onSubmit={submit}
                  />
                </div>
              </div>
            ) : (
              <div className="mx-auto max-w-4xl space-y-6 pb-2">
                {messages.map((m) =>
                  m.role === "user" ? (
                    <div key={m.id} className="flex justify-end">
                      <div className="max-w-[80%] rounded-[24px] border border-white/12 bg-white/[0.08] px-4 py-3 text-sm leading-6 text-white">
                        {m.text}
                      </div>
                    </div>
                  ) : (
                    <div key={m.id} className="space-y-3">
                      <div className="text-xs font-semibold uppercase tracking-[0.22em] text-white/42">
                        Agent Report
                      </div>
                      {m.report && <ReportView report={m.report} />}
                    </div>
                  ),
                )}
                {running && (
                  <div className="flex items-center gap-2 text-xs text-white/52">
                    <span className="h-2 w-2 animate-pulse rounded-full bg-trust-green" />
                    Researching product sources...
                  </div>
                )}
              </div>
            )}
          </div>

          {messages.length > 0 && (
            <div className="border-t border-white/10 bg-off-black/92 px-4 py-4 md:px-7">
              <SearchBox
                mode="dock"
                input={input}
                running={running}
                onInputChange={setInput}
                onSubmit={submit}
              />
            </div>
          )}
        </section>

        <aside className="hidden min-h-0 overflow-hidden rounded-[24px] border border-white/10 bg-off-black/88 shadow-[0_18px_56px_rgba(0,0,0,0.35)] lg:block">
          <WorkflowPanel activeIndex={activeStep} />
        </aside>
      </main>
    </div>
  );
}
