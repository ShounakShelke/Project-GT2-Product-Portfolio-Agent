import { useEffect, useRef, useState } from "react";
import { ArrowUp, Search } from "lucide-react";
import { PortfolioGenerator, SystemLogTerminal, type LogLine } from "./AgentTerminal";
import { DrafCrestLogo } from "./DrafCrestLogo";
import { ReportView, type AgentReport } from "./ReportView";
import { streamResearchQuery } from "@/lib/draf-api";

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
        const form = e.currentTarget;
        const formData = new FormData(form);
        const query = String(formData.get("query") ?? input);
        onSubmit(query);
      }}
      className={`mx-auto flex w-full items-center gap-3 border border-white/12 bg-white/[0.04] shadow-[0_18px_60px_rgba(0,0,0,0.42)] backdrop-blur-xl transition focus-within:border-white/35 focus-within:bg-white/[0.07] ${
        mode === "hero"
          ? "max-w-3xl rounded-[30px] px-5 py-4"
          : "max-w-3xl rounded-[24px] px-4 py-3"
      }`}
    >
      <Search className="h-5 w-5 shrink-0 text-white/50" />
      <input
        name="query"
        value={input}
        onChange={(e) => onInputChange(e.target.value)}
        onInput={(e) => onInputChange(e.currentTarget.value)}
        disabled={running}
        autoComplete="off"
        spellCheck={false}
        placeholder="Ask a product intelligence question..."
        className="min-w-0 flex-1 bg-transparent text-[15px] text-white outline-none placeholder:text-white/38 disabled:opacity-60"
      />
      <button
        type="submit"
        disabled={running}
        aria-label="Submit query"
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-white/20 bg-white text-black transition hover:bg-light-grey disabled:cursor-not-allowed disabled:opacity-30"
      >
        <ArrowUp className="h-4 w-4" />
      </button>
    </form>
  );
}

export function DrafWorkstation() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [logs, setLogs] = useState<LogLine[]>([]);
  const [running, setRunning] = useState(false);
  const [portfolioRunning, setPortfolioRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const convoRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!convoRef.current) return;
    convoRef.current.scrollTo({
      top: convoRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages]);

  const submit = async (q: string) => {
    if (!q.trim() || running) return;
    const userMsg: Message = { id: crypto.randomUUID(), role: "user", text: q };
    setMessages((m) => [...m, userMsg]);
    setInput("");
    setLogs((current) => [
      ...current,
      {
        ts: new Date().toLocaleTimeString(),
        msg: current.length ? "---- next query ----" : "---- research session started ----",
        kind: "info",
        channel: "chatbot",
      },
    ]);
    setError(null);
    setRunning(true);
    let stoppedWithError = false;

    try {
      await streamResearchQuery(q, (event) => {
        if (event.type === "log") {
          setLogs((current) => [...current, { ...event.payload, channel: "chatbot" }]);
        }
        if (event.type === "step") {
          return;
        }
        if (event.type === "report") {
          setMessages((current) => [
            ...current,
            { id: crypto.randomUUID(), role: "agent", report: event.payload },
          ]);
        }
        if (event.type === "error") {
          stoppedWithError = true;
          setError(event.payload.message);
          setLogs((current) => [
            ...current,
            {
              ts: new Date().toLocaleTimeString(),
              msg: `Chatbot stopped: ${event.payload.message}`,
              kind: "warn",
              channel: "chatbot",
            },
          ]);
        }
      });
    } catch (err) {
      const message = err instanceof Error ? err.message : "Backend unavailable";
      stoppedWithError = true;
      setError(message);
      setLogs((current) => [
        ...current,
        { ts: new Date().toLocaleTimeString(), msg: `Chatbot request failed: ${message}`, kind: "warn", channel: "chatbot" },
      ]);
    } finally {
      setLogs((current) => [
        ...current,
        {
          ts: new Date().toLocaleTimeString(),
          msg: stoppedWithError ? "Chatbot process stopped with an error" : "Chatbot process stopped",
          kind: stoppedWithError ? "warn" : "ok",
          channel: "chatbot",
        },
      ]);
      setRunning(false);
    }
  };

  return (
    <div className="relative h-screen overflow-hidden bg-pure-black text-white">
      <header className="fixed inset-x-0 top-0 z-40 px-4 pt-4">
        <div className="mx-auto flex max-w-[1560px] items-center justify-between gap-4 rounded-[24px] border border-white/12 bg-black/82 px-4 py-3 shadow-[0_20px_70px_rgba(0,0,0,0.55)] backdrop-blur-2xl">
          <div className="flex min-w-0 items-center gap-3">
            <DrafCrestLogo className="h-12 w-12 shrink-0" />
            <div className="min-w-0">
              <div className="truncate text-xl font-semibold leading-tight">DRAF</div>
              <div className="truncate text-xs font-medium text-white/45">Deep Research Agent Flow</div>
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

      <main className="grid h-full min-h-0 grid-cols-1 gap-3 overflow-hidden px-4 pb-4 pt-[92px] xl:grid-cols-[310px_minmax(0,1fr)_330px]">
        <aside className="hidden min-h-0 overflow-hidden xl:block">
          <SystemLogTerminal logs={logs} running={running || portfolioRunning} />
        </aside>

        <section className="flex min-h-0 flex-col overflow-hidden bg-black">
          <div ref={convoRef} className="min-h-0 flex-1 overflow-y-auto px-4 py-5 md:px-7">
            {messages.length === 0 ? (
              <div className="mx-auto flex h-full max-w-[800px] flex-col items-center justify-center text-center">
                <div className="w-full">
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
              <div className="mx-auto max-w-[800px] space-y-8 pb-2">
                {messages.map((m) =>
                  m.role === "user" ? (
                    <div key={m.id} className="flex justify-end">
                      <div className="max-w-[80%] rounded-[24px] border border-white/12 bg-white/[0.08] px-4 py-3 text-sm leading-6 text-white">
                        {m.text}
                      </div>
                    </div>
                  ) : (
                    <div key={m.id} className="flex justify-start">
                      {m.report && <ReportView report={m.report} />}
                    </div>
                  ),
                )}
                {running && (
                  <div className="flex justify-start">
                    <div className="inline-flex items-center gap-2 rounded-full bg-white/[0.045] px-4 py-2 text-sm text-white/60">
                      <span className="h-2 w-2 animate-pulse rounded-full bg-signal-green" />
                      DRAF is researching
                      <span className="cursor-blink" />
                    </div>
                  </div>
                )}
                {error && (
                  <div className="rounded-[18px] border border-signal-orange/30 bg-signal-orange/10 px-4 py-3 text-sm text-signal-orange">
                    {error}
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

        <aside className="hidden min-h-0 overflow-hidden xl:block">
          <PortfolioGenerator
            onLog={(line) => setLogs((current) => [...current, line])}
            onRunningChange={setPortfolioRunning}
          />
        </aside>
      </main>
    </div>
  );
}

