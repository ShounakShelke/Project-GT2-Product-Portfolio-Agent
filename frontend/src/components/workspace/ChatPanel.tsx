import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { Copy, RefreshCw, Send, Sparkles, Trash2, Paperclip, type LucideIcon } from "lucide-react";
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
      nodes.push(
        <code
          key={`${match.index}-code`}
          className="rounded bg-white/10 px-1 py-0.5 font-mono text-[0.92em] text-foreground"
        >
          {match[2]}
        </code>,
      );
    } else if (match[3]) {
      nodes.push(
        <strong key={`${match.index}-strong`} className="font-semibold text-foreground">
          {match[3]}
        </strong>,
      );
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
    rows.push(
      lines[index]
        .trim()
        .replace(/^\|/, "")
        .replace(/\|$/, "")
        .split("|")
        .map((cell) => cell.trim()),
    );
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
          <pre
            key={`code-${index}`}
            className="overflow-x-auto rounded-lg bg-black/40 border border-white/10 p-3 font-mono text-xs leading-5 text-foreground"
          >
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
                  {header.map((cell, cellIndex) => (
                    <th key={cellIndex} className="px-3 py-2 font-semibold text-foreground">
                      {inlineMarkdown(cell)}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {body.map((row, rowIndex) => (
                  <tr key={rowIndex} className="border-b border-white/10 align-top odd:bg-white/5">
                    {row.map((cell, cellIndex) => (
                      <td key={cellIndex} className="px-3 py-2 text-foreground/80">
                        {inlineMarkdown(cell)}
                      </td>
                    ))}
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
        output.push(
          <h3 key={`h-${index}`} className="pt-2 text-base font-semibold text-foreground">
            {inlineMarkdown(trimmed.replace(/^#{1,4}\s/, ""))}
          </h3>,
        );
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
          <ul key={`ul-${index}`} className="list-disc space-y-1 pl-5 text-sm leading-6 text-foreground/85">
            {items.map((item, itemIndex) => (
              <li key={itemIndex}>{inlineMarkdown(item)}</li>
            ))}
          </ul>,
        );
        continue;
      }

      output.push(
        <p key={`p-${index}`} className="text-sm leading-6 text-foreground/80">
          {inlineMarkdown(line)}
        </p>,
      );
      index += 1;
    }

    return output;
  }, [text]);

  return <div className="space-y-3">{blocks}</div>;
}

const STARTER_PROMPTS = [
  "Compare Tata Prima vs BharatBenz 4028",
  "Best truck for last-mile delivery in urban zones",
  "GVW and payload capacity of Ashok Leyland 2518",
  "Electric commercial vehicles available in India",
];

function CenterHeroIcon({ Icon }: { Icon: LucideIcon }) {
  return (
    <div className="grid h-16 w-16 place-items-center rounded-2xl border border-white/15 bg-black/30 shadow-[0_0_40px_rgba(0,0,0,0.8)]">
      <Icon className="h-8 w-8" />
    </div>
  );
}

/* ─── Full-page chat (home screen) ─────────────────────────── */
export function FullPageChat() {
  const { messages, sendMessage, regenerateLast, clearChat, isStreaming } = useWorkspace();
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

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
      <div className="flex-1 overflow-y-auto" id="chat-scroll-area">
        <div className="w-full px-6 lg:px-14 xl:px-20 py-6 pb-32">
          {messages.length === 0 ? (
            <div className="flex flex-col items-center justify-center min-h-[calc(100vh-220px)] text-center gap-10">
              <div className="space-y-2">
                <h1 className="text-3xl font-semibold text-foreground tracking-tight">What do you need help with today?</h1>
                <p className="text-sm text-muted-foreground max-w-xl leading-relaxed">
                  Ask questions and explore product portfolio intelligence.
                </p>
              </div>

              {/* Chat input card */}
              <div className="w-full max-w-4xl">
                <div className="mx-auto rounded-[28px] border border-white/25 bg-black/50 backdrop-blur-[1px] px-6 py-5">
                  <div className="flex items-end gap-4">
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
                      placeholder="Ask a question…"
                      className="flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-muted-foreground/40 text-foreground leading-6 min-h-[30px]"
                      style={{ maxHeight: "220px", overflowY: "auto" }}
                    />

                    <div className="flex items-center gap-2 pb-1">
                      {/* Attachment (icon-only) */}
                      <button
                        type="button"
                        className="grid h-11 w-11 place-items-center rounded-full border border-white/20 bg-black/40 text-foreground/70 hover:bg-white/5"
                        aria-label="Attachment"
                      >
                        <Paperclip className="h-5 w-5" />
                      </button>

                      <button
                        type="button"
                        onClick={submit}
                        disabled={!input.trim() || isStreaming}
                        className={cn(
                          "shrink-0 grid h-11 w-11 place-items-center rounded-full transition-all duration-200",
                          "border border-white/25 bg-black/60 text-foreground",
                          "hover:bg-white/10 hover:scale-105",
                          "disabled:opacity-40 disabled:hover:scale-100",
                        )}
                        aria-label="Send"
                      >
                        {isStreaming ? <RefreshCw className="h-5 w-5 animate-spin" /> : <Send className="h-5 w-5" />}
                      </button>
                    </div>
                  </div>
                </div>
              </div>

              {/* Starter prompts (static, no auto-run) */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 w-full max-w-3xl">
                {STARTER_PROMPTS.map((p) => (
                  <button
                    key={p}
                    type="button"
                    onClick={() => {
                      setInput(p);
                      textareaRef.current?.focus();
                    }}
                    className="text-left rounded-[14px] border border-white/10 bg-black/20 px-4 py-3 text-xs text-foreground/70 hover:text-foreground hover:bg-white/5"
                  >
                    {p}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <ol className="space-y-6">
              {messages.map((message) => (
                <li
                  key={message.id}
                  className={cn(
                    "flex gap-3 w-full",
                    message.role === "user" ? "justify-end" : "justify-start",
                  )}
                >
                  {message.role === "assistant" && (
                    <div className="shrink-0 mt-1">
                      <span className="grid h-8 w-8 place-items-center rounded-full border border-white/15 bg-black/30 text-foreground/70">
                        <Sparkles className="h-4 w-4" />
                      </span>
                    </div>
                  )}

                  <div
                    className={cn(
                      "flex flex-col gap-1.5 min-w-0",
                      message.role === "user" ? "items-end max-w-[70%]" : "items-start flex-1",
                    )}
                  >
                    {message.role === "user" ? (
                      <div className="rounded-3xl rounded-br-md bg-white/5 border border-white/10 px-5 py-3 text-sm leading-6 text-foreground">
                        {message.content}
                      </div>
                    ) : (
                      <div className="rounded-2xl rounded-bl-md bg-white/5 border border-white/10 px-5 py-4">
                        {message.content ? (
                          <Markdown text={message.content} />
                        ) : (
                          <div className="flex items-center gap-2 text-sm text-muted-foreground py-1">
                            <span className="h-2 w-2 animate-pulse rounded-full bg-white/30" />
                            <span className="h-2 w-2 animate-pulse rounded-full bg-white/30" style={{ animationDelay: "0.2s" }} />
                            <span className="h-2 w-2 animate-pulse rounded-full bg-white/30" style={{ animationDelay: "0.4s" }} />
                          </div>
                        )}
                      </div>
                    )}

                    {message.role === "assistant" && message.content && (
                      <div className="flex gap-1 opacity-40 transition-opacity hover:opacity-100">
                        <button
                          type="button"
                          onClick={() => {
                            navigator.clipboard.writeText(message.content);
                            toast.success("Copied");
                          }}
                          className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 text-foreground/70 hover:text-foreground transition"
                          aria-label="Copy response"
                        >
                          <Copy className="h-3.5 w-3.5" />
                        </button>
                        {message.id === messages[messages.length - 1]?.id && (
                          <button
                            type="button"
                            onClick={regenerateLast}
                            disabled={isStreaming}
                            className="grid h-7 w-7 place-items-center rounded-full hover:bg-white/10 disabled:opacity-35 text-foreground/70 hover:text-foreground transition"
                            aria-label="Regenerate response"
                          >
                            <RefreshCw className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    )}
                  </div>

                  {message.role === "user" && (
                    <div className="shrink-0 mt-1">
                      <span className="grid h-8 w-8 place-items-center rounded-full border border-white/15 bg-black/30 text-foreground/70 text-xs font-semibold">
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

      {/* Composer in conversation mode */}
      {messages.length > 0 && (
        <div className="fixed bottom-0 inset-x-0 z-30 pointer-events-none" style={{ paddingBottom: "20px" }}>
          <div className="mx-auto w-full px-6 lg:px-14 xl:px-20 pointer-events-auto">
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

            <div className="glass-strong flex items-end gap-3 rounded-[20px] border border-white/10 px-5 py-3.5">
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
                placeholder="Ask a question…"
                className="flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-muted-foreground/40 text-foreground leading-6 min-h-[24px]"
                style={{ maxHeight: "160px", overflowY: "auto" }}
              />

              <button
                type="button"
                onClick={submit}
                disabled={!input.trim() || isStreaming}
                className={cn(
                  "shrink-0 grid h-9 w-9 place-items-center rounded-full transition-all duration-200",
                  "bg-black/40 text-foreground",
                  "border border-white/15",
                  "hover:bg-white/10",
                  "disabled:opacity-35",
                )}
                aria-label="Send"
              >
                {isStreaming ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

/* Floating chat widget: not used in this redesigned homepage.
   Kept as a no-op export for compatibility with existing imports. */
export function ChatPanel() {
  return null;
}

