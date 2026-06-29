import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Copy, RefreshCw, Send, Sparkles, Trash2, MessageCircle, ChevronDown, Truck } from "lucide-react";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useWorkspace } from "@/lib/workspace-context";
import { cn } from "@/lib/utils";

/* ─── Inline Markdown helpers ─────────────────────────────── */
function inlineMarkdown(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  const pattern = /(`([^`]+)`|\*\*([^*]+)\*\*)/g;
  let cursor = 0;
  let match: RegExpExecArray | null;

  while ((match = pattern.exec(text))) {
    if (match.index > cursor) nodes.push(text.slice(cursor, match.index));
    if (match[2]) {
      nodes.push(<code key={`${match.index}-code`} className="rounded bg-primary/10 px-1 py-0.5 font-mono text-[0.92em] text-primary">{match[2]}</code>);
    } else if (match[3]) {
      nodes.push(<strong key={`${match.index}-strong`} className="font-semibold text-foreground">{match[3]}</strong>);
    }
    cursor = pattern.lastIndex;
  }
  if (cursor < text.length) nodes.push(text.slice(cursor));
  return nodes;
}

function parseTable(lines: string[], start: number) {
  const rows: string[][] = [];
  let index = start;
  while (index < lines.length && lines[index].trim().startsWith("|")) {
    rows.push(lines[index].trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim()));
    index += 1;
  }
  return { rows, next: index };
}

function Markdown({ text }: { text: string }) {
  const blocks = useMemo(() => {
    const lines = text.split("\n");
    const output: ReactNode[] = [];
    let index = 0;

    while (index < lines.length) {
      const line = lines[index];
      const trimmed = line.trim();

      if (!trimmed) { index += 1; continue; }

      if (trimmed.startsWith("```")) {
        const code: string[] = [];
        index += 1;
        while (index < lines.length && !lines[index].trim().startsWith("```")) {
          code.push(lines[index]);
          index += 1;
        }
        index += 1;
        output.push(
          <pre key={`code-${index}`} className="overflow-x-auto rounded-lg bg-black/40 border border-white/10 p-3 font-mono text-xs leading-5 text-emerald-300">
            <code>{code.join("\n")}</code>
          </pre>,
        );
        continue;
      }

      if (trimmed.startsWith("|")) {
        const { rows, next } = parseTable(lines, index);
        const header = rows[0] ?? [];
        const body = rows.slice(rows[1]?.every((cell) => /^:?-{3,}:?$/.test(cell)) ? 2 : 1);
        output.push(
          <div key={`table-${index}`} className="overflow-x-auto py-2">
            <table className="w-full min-w-[620px] border-collapse text-left text-xs">
              <thead>
                <tr className="border-b border-white/20">
                  {header.map((cell, cellIndex) => <th key={cellIndex} className="px-3 py-2 font-semibold text-primary">{inlineMarkdown(cell)}</th>)}
                </tr>
              </thead>
              <tbody>
                {body.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b border-white/10 align-top odd:bg-white/5">
                    {row.map((cell, cellIndex) => <td key={cellIndex} className="px-3 py-2 text-foreground/80">{inlineMarkdown(cell)}</td>)}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>,
        );
        index = next;
        continue;
      }

      if (/^#{1,4}\s/.test(trimmed)) {
        output.push(<h3 key={`h-${index}`} className="pt-2 text-base font-semibold text-foreground">{inlineMarkdown(trimmed.replace(/^#{1,4}\s/, ""))}</h3>);
        index += 1;
        continue;
      }

      if (/^[-*]\s+/.test(trimmed)) {
        const items: string[] = [];
        while (index < lines.length && /^[-*]\s+/.test(lines[index].trim())) {
          items.push(lines[index].trim().replace(/^[-*]\s+/, ""));
          index += 1;
        }
        output.push(
          <ul key={`ul-${index}`} className="list-disc space-y-1 pl-5 text-sm leading-6 text-foreground/82">
            {items.map((item, itemIndex) => <li key={itemIndex}>{inlineMarkdown(item)}</li>)}
          </ul>,
        );
        continue;
      }

      output.push(<p key={`p-${index}`} className="text-sm leading-6 text-foreground/80">{inlineMarkdown(line)}</p>);
      index += 1;
    }

    return output;
  }, [text]);

  return <div className="space-y-3">{blocks}</div>;
}

/* ─── Suggestion chips shown on empty state ───────────────── */
const SUGGESTIONS = [
  "Compare Tata Prima vs BharatBenz 4028",
  "Best truck for last-mile delivery in urban zones",
  "GVW and payload capacity of Ashok Leyland 2518",
  "Electric commercial vehicles available in India",
];

/* ─── Full-page chat (home screen) ───────────────────────────
   Renders as a true full-viewport chat like ChatGPT / Gemini.
   Used only when no panel is active.                          */
export function FullPageChat() {
  const { messages, sendMessage, regenerateLast, clearChat, isStreaming } = useWorkspace();
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  /* auto-scroll to latest message */
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  /* auto-resize textarea */
  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [input]);

  const submit = async () => {
    const value = input.trim();
    if (!value || isStreaming) return;
    setInput("");
    try {
      await sendMessage(value);
    } catch (error) {
      toast.error("Request failed", {
        description: error instanceof Error ? error.message.slice(0, 120) : "Backend unavailable",
      });
    }
  };

  return (
    <div className="fixed inset-0 flex flex-col" style={{ paddingTop: "72px" }}>
      {/* ── Message list ──────────────────────────────────── */}
      <div className="flex-1 overflow-y-auto" id="chat-scroll-area">
        <div className="w-full px-6 lg:px-14 xl:px-20 py-6 pb-32">
          {messages.length === 0 ? (
            /* ── Empty / welcome state ──────────────────── */
            <div className="flex flex-col items-center justify-center min-h-[calc(100vh-220px)] gap-8 text-center">
              {/* Icon */}
              <div className="relative" style={{ paddingBottom: '0' }}>
                <div className="grid h-16 w-16 place-items-center rounded-2xl bg-primary/20 text-primary shadow-[0_0_40px_oklch(0.72_0.18_210/0.35)]">
                  <Truck className="h-8 w-8" />
                </div>
                <span className="absolute -right-1 -top-1 h-3 w-3 rounded-full bg-emerald-500 shadow-[0_0_8px_oklch(0.72_0.2_160/0.7)]" />
              </div>

              {/* Heading */}
              <div className="space-y-2">
                <h1 className="text-2xl font-semibold text-foreground tracking-tight">
                  Product Portfolio Agent
                </h1>
                <p className="text-sm text-muted-foreground max-w-sm leading-relaxed">
                  Ask about OEMs, product fit, procurement tradeoffs, or portfolio evidence.
                </p>
              </div>

              {/* Suggestion chips */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 w-full max-w-lg">
                {SUGGESTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => {
                      setInput(s);
                      textareaRef.current?.focus();
                    }}
                    className="glass-strong rounded-[14px] border border-white/10 px-4 py-3 text-left text-xs text-foreground/70 transition hover:border-primary/30 hover:text-foreground hover:bg-primary/5"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            /* ── Message thread ─────────────────────────── */
            <ol className="space-y-6">
              {messages.map((message, index) => (
                <li
                  key={message.id}
                  className={cn("flex gap-3 w-full", message.role === "user" ? "justify-end" : "justify-start")}
                >
                  {/* Assistant avatar */}
                  {message.role === "assistant" && (
                    <div className="shrink-0 mt-1">
                      <span className="grid h-8 w-8 place-items-center rounded-full bg-primary/20 text-primary shadow-[0_0_12px_oklch(0.72_0.18_210/0.3)]">
                        <Sparkles className="h-4 w-4" />
                      </span>
                    </div>
                  )}

                  <div className={cn("flex flex-col gap-1.5 min-w-0", message.role === "user" ? "items-end max-w-[70%]" : "items-start flex-1")}>
                    {message.role === "user" ? (
                      /* User bubble */
                      <div className="rounded-3xl rounded-br-md bg-primary px-5 py-3 text-sm leading-6 text-primary-foreground shadow-[0_4px_20px_oklch(0.72_0.18_210/0.25)]">
                        {message.content}
                      </div>
                    ) : (
                      /* Assistant bubble — white card style like reference image */
                      <div className="rounded-2xl rounded-bl-md bg-white/[0.06] border border-white/10 px-5 py-4 shadow-[0_2px_12px_rgba(0,0,0,0.3)]">
                        {message.content ? (
                          <Markdown text={message.content} />
                        ) : (
                          <div className="flex items-center gap-2 text-sm text-muted-foreground py-1">
                            <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
                            <span className="h-2 w-2 animate-pulse rounded-full bg-primary" style={{ animationDelay: "0.2s" }} />
                            <span className="h-2 w-2 animate-pulse rounded-full bg-primary" style={{ animationDelay: "0.4s" }} />
                          </div>
                        )}
                      </div>
                    )}

                    {/* Message actions */}
                    {message.role === "assistant" && message.content && (
                      <div className="flex gap-1 opacity-40 transition-opacity hover:opacity-100">
                        <button
                          type="button"
                          onClick={() => { navigator.clipboard.writeText(message.content); toast.success("Copied"); }}
                          className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 text-foreground/60 hover:text-foreground transition"
                          aria-label="Copy response"
                        >
                          <Copy className="h-3.5 w-3.5" />
                        </button>
                        {index === messages.length - 1 && (
                          <button
                            type="button"
                            onClick={regenerateLast}
                            disabled={isStreaming}
                            className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 disabled:opacity-35 text-foreground/60 hover:text-foreground transition"
                            aria-label="Regenerate response"
                          >
                            <RefreshCw className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    )}
                  </div>

                  {/* User avatar */}
                  {message.role === "user" && (
                    <div className="shrink-0 mt-1">
                      <span className="grid h-8 w-8 place-items-center rounded-full bg-white/10 text-foreground/60 text-xs font-semibold">
                        U
                      </span>
                    </div>
                  )}
                </li>
              ))}
              <div ref={bottomRef} />
            </ol>
          )}
        </div>
      </div>

      {/* ── Floating input bar — fixed pill at bottom ─────────── */}
      <div className="fixed bottom-0 inset-x-0 z-30 pointer-events-none" style={{ paddingBottom: "20px" }}>
        <div className="mx-auto w-full px-6 lg:px-14 xl:px-20 pointer-events-auto">
          {/* Clear chat link */}
          {messages.length > 0 && (
            <div className="mb-2 flex justify-end">
              <button
                type="button"
                onClick={clearChat}
                disabled={isStreaming}
                className="flex items-center gap-1.5 rounded-full px-3 py-1 text-xs text-muted-foreground/50 hover:text-muted-foreground hover:bg-white/5 transition disabled:opacity-40"
              >
                <Trash2 className="h-3 w-3" />
                Clear chat
              </button>
            </div>
          )}

          {/* Floating pill input */}
          <div
            className="glass-strong flex items-end gap-3 rounded-[20px] border border-white/10 px-5 py-3.5"
            style={{
              boxShadow: "0 8px 32px rgba(0,0,0,0.55), 0 0 0 1px oklch(1 0 0 / 0.06)",
            }}
          >
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  submit();
                }
              }}
              rows={1}
              placeholder="Ask about OEMs, product fit, procurement tradeoffs, or portfolio evidence..."
              className="flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-muted-foreground/40 text-foreground leading-6 min-h-[24px]"
              style={{ maxHeight: "160px", overflowY: "auto" }}
            />
            <button
              type="button"
              onClick={submit}
              disabled={!input.trim() || isStreaming}
              className={cn(
                "shrink-0 grid h-9 w-9 place-items-center rounded-full transition-all duration-200",
                "bg-primary text-primary-foreground",
                "shadow-[0_0_16px_oklch(0.72_0.18_210/0.4)]",
                "hover:scale-105 hover:shadow-[0_0_24px_oklch(0.72_0.18_210/0.6)]",
                "disabled:opacity-35 disabled:hover:scale-100 disabled:shadow-none",
              )}
              aria-label="Send"
            >
              {isStreaming ? (
                <RefreshCw className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
            </button>
          </div>

          <p className="mt-2 text-center text-[10px] text-muted-foreground/25 tracking-wide">
            Powered by DRAF · Neo4j · Gemini · Groq · Tavily · Firecrawl
          </p>
        </div>
      </div>
    </div>
  );
}

/* ─── Floating chat widget (shown when a panel is open) ───── */
export function ChatPanel() {
  const { messages, sendMessage, regenerateLast, clearChat, isStreaming } = useWorkspace();
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages, open]);

  const submit = async () => {
    const value = input.trim();
    if (!value || isStreaming) return;
    setInput("");
    if (!open) setOpen(true);
    try {
      await sendMessage(value);
    } catch (error) {
      toast.error("Chat request failed", { description: error instanceof Error ? error.message.slice(0, 120) : "Backend unavailable" });
    }
  };

  const unread = messages.filter((m) => m.role === "assistant" && m.content).length;

  return (
    <>
      {/* ── Floating chat window ─────────────────────────── */}
      <div
        className={cn(
          "fixed bottom-24 right-5 z-40 flex flex-col overflow-hidden rounded-[22px] shadow-[var(--shadow-float)]",
          "glass-strong panel-card-border",
          "w-[min(440px,calc(100vw-24px))]",
          "transition-all duration-500 ease-[cubic-bezier(0.16,1,0.3,1)]",
          open
            ? "h-[70vh] max-h-[600px] translate-y-0 scale-100 opacity-100 pointer-events-auto"
            : "h-0 translate-y-4 scale-95 opacity-0 pointer-events-none",
        )}
        aria-hidden={!open}
      >
        {/* Header */}
        <header className="flex shrink-0 items-center justify-between border-b border-white/10 px-5 py-3">
          <div className="flex min-w-0 items-center gap-3">
            <span className="grid h-9 w-9 place-items-center rounded-full bg-primary/20 text-primary shadow-[0_0_12px_oklch(0.72_0.18_210/0.4)]">
              <Sparkles className="h-4 w-4" />
            </span>
            <div className="min-w-0">
              <h2 className="truncate text-sm font-semibold text-foreground">Product Portfolio Agent</h2>
              <p className="truncate text-[11px] text-muted-foreground">Streaming commercial vehicle intelligence</p>
            </div>
          </div>
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={regenerateLast}
              disabled={isStreaming || messages.length === 0}
              className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/10 disabled:opacity-35 text-foreground/60 hover:text-foreground"
              aria-label="Regenerate"
            >
              <RefreshCw className={cn("h-4 w-4", isStreaming && "animate-spin")} />
            </button>
            <button
              type="button"
              onClick={clearChat}
              disabled={isStreaming || messages.length === 0}
              className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/10 disabled:opacity-35 text-foreground/60 hover:text-foreground"
              aria-label="Clear chat"
            >
              <Trash2 className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => setOpen(false)}
              className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/10 text-foreground/60 hover:text-foreground"
              aria-label="Collapse chat"
            >
              <ChevronDown className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* Messages */}
        <ScrollArea className="flex-1">
          <div ref={scrollRef} className="mx-auto max-w-full px-4 py-5">
            {messages.length === 0 ? (
              <div className="flex min-h-[200px] flex-col items-center justify-center text-center">
                <div className="grid h-12 w-12 place-items-center rounded-2xl bg-primary/20 text-primary">
                  <Sparkles className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-base font-semibold text-foreground">Ask a portfolio question</h3>
                <p className="mt-1.5 max-w-xs text-xs leading-5 text-muted-foreground">
                  Ask about OEMs, compare models, or explore vehicle intelligence.
                </p>
              </div>
            ) : (
              <ol className="space-y-5">
                {messages.map((message, index) => (
                  <li key={message.id} className={cn("flex", message.role === "user" ? "justify-end" : "justify-start")}>
                    {message.role === "user" ? (
                      <div className="max-w-[85%] rounded-3xl rounded-br-md bg-primary px-4 py-2.5 text-sm leading-6 text-primary-foreground shadow-[var(--shadow-soft)]">
                        {message.content}
                      </div>
                    ) : (
                      <div className="max-w-[92%]">
                        <div className="rounded-2xl rounded-bl-md bg-white/5 border border-white/10 px-4 py-3">
                          {message.content ? <Markdown text={message.content} /> : (
                            <div className="flex items-center gap-2 text-sm text-muted-foreground">
                              <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
                              Researching…
                            </div>
                          )}
                        </div>
                        {message.content && (
                          <div className="mt-1.5 flex gap-1 opacity-50 transition hover:opacity-100">
                            <button
                              type="button"
                              onClick={() => { navigator.clipboard.writeText(message.content); toast.success("Copied"); }}
                              className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 text-foreground/60 hover:text-foreground"
                              aria-label="Copy response"
                            >
                              <Copy className="h-3.5 w-3.5" />
                            </button>
                            {index === messages.length - 1 && (
                              <button
                                type="button"
                                onClick={regenerateLast}
                                disabled={isStreaming}
                                className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 disabled:opacity-35 text-foreground/60 hover:text-foreground"
                                aria-label="Regenerate response"
                              >
                                <RefreshCw className="h-3.5 w-3.5" />
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    )}
                  </li>
                ))}
              </ol>
            )}
          </div>
        </ScrollArea>

        {/* Input */}
        <footer className="shrink-0 border-t border-white/10 p-3">
          <div className="glass flex items-end gap-2 rounded-[16px] p-2 pl-4 border border-white/10">
            <textarea
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey) {
                  event.preventDefault();
                  submit();
                }
              }}
              rows={1}
              placeholder="Ask about OEMs, product fit, procurement…"
              className="max-h-32 min-h-9 flex-1 resize-none bg-transparent py-2 text-sm outline-none placeholder:text-muted-foreground/50 text-foreground"
            />
            <button
              type="button"
              onClick={submit}
              disabled={!input.trim() || isStreaming}
              className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground transition hover:scale-105 disabled:opacity-40 disabled:hover:scale-100 shadow-[0_0_12px_oklch(0.72_0.18_210/0.4)]"
              aria-label="Send"
            >
              <Send className="h-4 w-4" />
            </button>
          </div>
        </footer>
      </div>

      {/* ── Floating bubble button ─────────────────────────── */}
      <button
        type="button"
        id="chat-bubble-toggle"
        onClick={() => setOpen((v) => !v)}
        className={cn(
          "fixed bottom-5 right-5 z-50 flex h-14 w-14 items-center justify-center rounded-full transition-all duration-300",
          "bg-primary text-primary-foreground shadow-[0_0_24px_oklch(0.72_0.18_210/0.5),0_4px_12px_rgba(0,0,0,0.5)]",
          "hover:scale-110 active:scale-95",
        )}
        aria-label={open ? "Collapse chat" : "Open chat"}
      >
        {open ? (
          <ChevronDown className="h-6 w-6" />
        ) : (
          <>
            <MessageCircle className="h-6 w-6" />
            {!open && unread > 0 && (
              <span className="absolute -right-0.5 -top-0.5 flex h-5 w-5 items-center justify-center rounded-full bg-emerald-500 text-[10px] font-bold text-white">
                {unread > 9 ? "9+" : unread}
              </span>
            )}
          </>
        )}
      </button>
    </>
  );
}
