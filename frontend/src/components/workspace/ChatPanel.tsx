import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Copy, RefreshCw, Send, Sparkles, Trash2, X } from "lucide-react";
import { toast } from "sonner";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useWorkspace } from "@/lib/workspace-context";
import { cn } from "@/lib/utils";

function inlineMarkdown(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  const pattern = /(`([^`]+)`|\*\*([^*]+)\*\*)/g;
  let cursor = 0;
  let match: RegExpExecArray | null;

  while ((match = pattern.exec(text))) {
    if (match.index > cursor) nodes.push(text.slice(cursor, match.index));
    if (match[2]) {
      nodes.push(<code key={`${match.index}-code`} className="rounded bg-foreground/[0.07] px-1 py-0.5 font-mono text-[0.92em]">{match[2]}</code>);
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

      if (!trimmed) {
        index += 1;
        continue;
      }

      if (trimmed.startsWith("```")) {
        const code: string[] = [];
        index += 1;
        while (index < lines.length && !lines[index].trim().startsWith("```")) {
          code.push(lines[index]);
          index += 1;
        }
        index += 1;
        output.push(
          <pre key={`code-${index}`} className="overflow-x-auto rounded-lg bg-foreground/[0.06] p-3 font-mono text-xs leading-5">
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
                <tr className="border-b border-border/70">
                  {header.map((cell, cellIndex) => <th key={cellIndex} className="px-3 py-2 font-semibold">{inlineMarkdown(cell)}</th>)}
                </tr>
              </thead>
              <tbody>
                {body.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b border-border/40 align-top">
                    {row.map((cell, cellIndex) => <td key={cellIndex} className="px-3 py-2 text-foreground/78">{inlineMarkdown(cell)}</td>)}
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
        output.push(<h3 key={`h-${index}`} className="pt-2 text-base font-semibold">{inlineMarkdown(trimmed.replace(/^#{1,4}\s/, ""))}</h3>);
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

      output.push(<p key={`p-${index}`} className="text-sm leading-6 text-foreground/84">{inlineMarkdown(line)}</p>);
      index += 1;
    }

    return output;
  }, [text]);

  return <div className="space-y-3">{blocks}</div>;
}

export function ChatPanel() {
  const { activePanel, setActivePanel, messages, sendMessage, regenerateLast, clearChat, isStreaming } = useWorkspace();
  const open = activePanel === "chat";
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messages, open]);

  const submit = async () => {
    const value = input.trim();
    if (!value || isStreaming) return;
    setInput("");
    try {
      await sendMessage(value);
    } catch (error) {
      toast.error("Chat request failed", { description: error instanceof Error ? error.message.slice(0, 120) : "Backend unavailable" });
    }
  };

  return (
    <section
      className={cn(
        "glass-strong fixed left-1/2 top-20 z-40 flex h-[78vh] w-[min(1080px,92vw)] -translate-x-1/2 flex-col overflow-hidden rounded-[22px] shadow-[var(--shadow-float)]",
        "transition-all duration-500 ease-[cubic-bezier(0.16,1,0.3,1)]",
        open ? "translate-y-0 scale-100 opacity-100" : "pointer-events-none -translate-y-16 scale-95 opacity-0",
      )}
      aria-hidden={!open}
    >
      <header className="flex items-center justify-between border-b border-border/70 px-5 py-3">
        <div className="flex min-w-0 items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-full bg-primary/15 text-primary">
            <Sparkles className="h-4 w-4" />
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-sm font-semibold">Product Portfolio Agent</h2>
            <p className="truncate text-xs text-muted-foreground">Streaming commercial vehicle intelligence</p>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button type="button" onClick={regenerateLast} disabled={isStreaming || messages.length === 0} className="grid h-8 w-8 place-items-center rounded-full hover:bg-foreground/5 disabled:opacity-35" aria-label="Regenerate">
            <RefreshCw className={cn("h-4 w-4", isStreaming && "animate-spin")} />
          </button>
          <button type="button" onClick={clearChat} disabled={isStreaming || messages.length === 0} className="grid h-8 w-8 place-items-center rounded-full hover:bg-foreground/5 disabled:opacity-35" aria-label="Clear chat">
            <Trash2 className="h-4 w-4" />
          </button>
          <button type="button" onClick={() => setActivePanel(null)} className="grid h-8 w-8 place-items-center rounded-full hover:bg-foreground/5" aria-label="Close chat">
            <X className="h-4 w-4" />
          </button>
        </div>
      </header>

      <ScrollArea className="flex-1">
        <div ref={scrollRef} className="mx-auto max-w-3xl px-5 py-6">
          {messages.length === 0 ? (
            <div className="flex min-h-[42vh] flex-col items-center justify-center text-center">
              <div className="grid h-14 w-14 place-items-center rounded-2xl bg-primary/15 text-primary">
                <Sparkles className="h-6 w-6" />
              </div>
              <h3 className="mt-5 text-xl font-semibold">Ask a portfolio intelligence question</h3>
              <p className="mt-2 max-w-md text-sm leading-6 text-muted-foreground">
                Ask about OEMs, compare models, or explore portfolio intelligence. Each session starts fresh.
              </p>
            </div>
          ) : (
            <ol className="space-y-6">
              {messages.map((message, index) => (
                <li key={message.id} className={cn("flex", message.role === "user" ? "justify-end" : "justify-start")}>
                  {message.role === "user" ? (
                    <div className="max-w-[80%] rounded-3xl rounded-br-md bg-primary px-4 py-2.5 text-sm leading-6 text-primary-foreground shadow-[var(--shadow-soft)]">
                      {message.content}
                    </div>
                  ) : (
                    <div className="max-w-[88%]">
                      <div className="rounded-2xl rounded-bl-md bg-white/52 px-4 py-3 shadow-sm">
                        {message.content ? <Markdown text={message.content} /> : (
                          <div className="flex items-center gap-2 text-sm text-muted-foreground">
                            <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-600" />
                            Researching
                          </div>
                        )}
                      </div>
                      {message.content && (
                        <div className="mt-2 flex gap-1 opacity-70 transition hover:opacity-100">
                          <button
                            type="button"
                            onClick={() => {
                              navigator.clipboard.writeText(message.content);
                              toast.success("Copied");
                            }}
                            className="grid h-7 w-7 place-items-center rounded-full hover:bg-foreground/5"
                            aria-label="Copy response"
                          >
                            <Copy className="h-3.5 w-3.5" />
                          </button>
                          {index === messages.length - 1 && (
                            <button type="button" onClick={regenerateLast} disabled={isStreaming} className="grid h-7 w-7 place-items-center rounded-full hover:bg-foreground/5 disabled:opacity-35" aria-label="Regenerate response">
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

      <footer className="border-t border-border/70 p-4">
        <div className="glass mx-auto flex max-w-3xl items-end gap-2 rounded-[18px] p-2 pl-4">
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
            placeholder="Ask about OEMs, product fit, procurement tradeoffs, or portfolio evidence..."
            className="max-h-40 min-h-9 flex-1 resize-none bg-transparent py-2 text-sm outline-none placeholder:text-muted-foreground/70"
          />
          <button
            type="button"
            onClick={submit}
            disabled={!input.trim() || isStreaming}
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground transition hover:scale-105 disabled:opacity-40 disabled:hover:scale-100"
            aria-label="Send"
          >
            <Send className="h-4 w-4" />
          </button>
        </div>
      </footer>
    </section>
  );
}
