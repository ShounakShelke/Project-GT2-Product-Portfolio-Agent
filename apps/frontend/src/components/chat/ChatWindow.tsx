import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { motion, AnimatePresence } from "framer-motion";
import {
  ArrowUp,
  Paperclip,
  Sparkles,
  Trash2,
  Copy,
  Check,
  Download,
  ExternalLink,
  RefreshCw,
} from "lucide-react";
import { Switch } from "@radix-ui/react-switch";
import { useWorkspace, type ChatbotVersion } from "@/lib/workspace-context";
import { downloadText } from "@/lib/product-portfolio-api";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

export function ChatWindow() {
  const {
    messages,
    sendMessage,
    regenerateLast,
    clearChat,
    isStreaming,
    chatbotVersion,
    setChatbotVersion,
    maxThinking,
    setMaxThinking,
  } = useWorkspace();
  const [input, setInput] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);
  const taRef = useRef<HTMLTextAreaElement>(null);
  const hasChat = messages.length > 0;

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages, isStreaming]);

  useEffect(() => {
    taRef.current?.focus();
  }, [messages.length, isStreaming]);

  async function submit(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isStreaming) return;
    setInput("");
    try {
      await sendMessage(trimmed);
    } catch (error) {
      toast.error("Request failed", {
        description:
          error instanceof Error
            ? error.message.slice(0, 120)
            : "Backend unavailable",
      });
    }
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit(input);
    }
  }

  function onClear() {
    clearChat();
    toast.success("Conversation cleared");
  }

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col">
      {hasChat ? (
        <>
          <div className="flex items-center justify-between border-b border-border px-6 py-3">
            <div className="text-sm font-medium text-foreground">
              Product Portfolio Agent
            </div>
            <div className="flex items-center gap-2">
              <Button
                variant="ghost"
                size="sm"
                onClick={onClear}
                disabled={isStreaming}
                className="text-muted-foreground hover:text-destructive gap-1.5"
              >
                <Trash2 className="h-3.5 w-3.5" />
                Clear
              </Button>
            </div>
          </div>
          <div ref={scrollRef} className="flex-1 overflow-y-auto">
            <div className="mx-auto max-w-3xl px-4 py-8 space-y-8">
              <AnimatePresence initial={false}>
                {messages.map((m) => (
                  <Message
                    key={m.id}
                    m={m}
                    isLast={m.id === messages[messages.length - 1]?.id}
                    onRegenerate={regenerateLast}
                    isStreaming={isStreaming}
                  />
                ))}
              </AnimatePresence>
              {isStreaming &&
                messages[messages.length - 1]?.role === "assistant" &&
                !messages[messages.length - 1]?.content && (
                  <ThinkingIndicator />
                )}
            </div>
          </div>
          <div className="border-t border-border bg-background px-4 py-4">
            <div className="mx-auto max-w-3xl">
              <div className="flex items-center gap-4 mb-3">
                <select
                  value={chatbotVersion}
                  onChange={(e) =>
                    setChatbotVersion(e.target.value as ChatbotVersion)
                  }
                  className="flex h-8 w-[140px] items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <option value="Portfolio_V1">Portfolio_V1</option>
                  <option value="Portfolio_V2">Portfolio_V2</option>
                </select>
                <div className="flex items-center gap-2 text-sm">
                  <Switch
                    checked={maxThinking}
                    onCheckedChange={setMaxThinking}
                    className="data-[state=checked]:bg-tata-blue"
                  />
                  <span className="text-muted-foreground">MaxThinking</span>
                </div>
              </div>
              <Composer
                input={input}
                setInput={setInput}
                onSubmit={() => submit(input)}
                onKeyDown={onKeyDown}
                taRef={taRef}
                pending={isStreaming}
              />
              <div className="mt-1.5 px-1 text-[11px] text-muted-foreground">
                Connected to FastAPI · streaming via /query/stream
              </div>
            </div>
          </div>
        </>
      ) : (
        <div className="flex-1 overflow-y-auto">
          <div className="mx-auto flex min-h-full max-w-3xl flex-col items-center justify-center px-4 py-16">
            <div className="mb-2 flex h-12 w-12 items-center justify-center rounded-xl bg-tata-blue text-white">
              <Sparkles className="h-5 w-5" />
            </div>
            <h1 className="text-3xl font-semibold tracking-tight text-foreground text-center">
              Product Portfolio Agent
            </h1>
            <p className="mt-2 text-base text-muted-foreground text-center max-w-xl">
              Ask questions, generate portfolios, compare OEMs, and explore
              product intelligence.
            </p>
            <div className="mt-8 w-full">
              <Composer
                input={input}
                setInput={setInput}
                onSubmit={() => submit(input)}
                onKeyDown={onKeyDown}
                taRef={taRef}
                pending={isStreaming}
                variant="hero"
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Message({
  m,
  isLast,
  onRegenerate,
  isStreaming,
}: {
  m: ReturnType<typeof useWorkspace>["messages"][number];
  isLast: boolean;
  onRegenerate: () => Promise<void>;
  isStreaming: boolean;
}) {
  const [copied, setCopied] = useState(false);

  if (m.role === "user") {
    return (
      <motion.div
        initial={{ opacity: 0, y: 6 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex justify-end"
      >
        <div className="max-w-[85%] rounded-2xl bg-tata-blue px-4 py-2.5 text-sm text-white shadow-sm">
          {m.content}
        </div>
      </motion.div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      className="group flex gap-3"
    >
      <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-tata-blue text-white text-[11px] font-semibold">
        PRO
      </div>
      <div className="min-w-0 flex-1">
        <div className="prose-chat text-[15px]">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {m.content || "…"}
          </ReactMarkdown>
        </div>

        {m.report?.sources && m.report.sources.length > 0 && (
          <div className="mt-4 space-y-2">
            <div className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Sources
            </div>
            <div className="grid gap-2 sm:grid-cols-2">
              {m.report.sources.slice(0, 6).map((source, index) => (
                <SourceCard key={`${source.url}-${index}`} source={source} />
              ))}
            </div>
          </div>
        )}

        {m.content && (
          <div className="mt-2 flex items-center gap-2 opacity-0 group-hover:opacity-100 transition">
            <button
              onClick={() => {
                navigator.clipboard.writeText(m.content);
                setCopied(true);
                setTimeout(() => setCopied(false), 1200);
              }}
              className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground"
            >
              {copied ? (
                <Check className="h-3 w-3" />
              ) : (
                <Copy className="h-3 w-3" />
              )}
              {copied ? "Copied" : "Copy"}
            </button>
            {m.report && (
              <button
                onClick={() => {
                  const filename = `portfolio_report_${new Date().toISOString().slice(0, 10)}.md`;
                  downloadText(m.content, filename);
                  toast.success("Report downloaded");
                }}
                className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground"
              >
                <Download className="h-3 w-3" />
                Download
              </button>
            )}
            {isLast && (
              <button
                onClick={() => onRegenerate()}
                disabled={isStreaming}
                className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground disabled:opacity-40"
              >
                <RefreshCw className="h-3 w-3" />
                Regenerate
              </button>
            )}
          </div>
        )}
      </div>
    </motion.div>
  );
}

function SourceCard({
  source,
}: {
  source: {
    title?: string;
    url?: string;
    official?: boolean;
    snippet?: string | null;
    evidenceCount?: number;
  };
}) {
  const title = source.title || "Source";
  const url = source.url || "";

  return (
    <div className="rounded-lg border border-border bg-card p-3 text-xs">
      <div className="flex items-start justify-between gap-2">
        <div className="font-medium text-foreground line-clamp-2">{title}</div>
        {source.official && (
          <span className="shrink-0 rounded-full bg-tata-blue/10 px-2 py-0.5 text-[10px] font-medium text-tata-blue">
            Official
          </span>
        )}
      </div>
      {source.snippet && (
        <p className="mt-1.5 text-muted-foreground line-clamp-2">
          {source.snippet}
        </p>
      )}
      <div className="mt-2 flex items-center justify-between gap-2">
        {url ? (
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 text-tata-blue hover:underline truncate"
          >
            <ExternalLink className="h-3 w-3 shrink-0" />
            <span className="truncate">{safeHostname(url)}</span>
          </a>
        ) : (
          <span className="text-muted-foreground">No URL</span>
        )}
        {typeof source.evidenceCount === "number" &&
          source.evidenceCount > 0 && (
            <span className="text-muted-foreground">
              {source.evidenceCount} refs
            </span>
          )}
      </div>
    </div>
  );
}

function ThinkingIndicator() {
  return (
    <div className="flex gap-3">
      <div className="mt-0.5 flex h-7 w-7 items-center justify-center rounded-md bg-tata-blue text-white text-[11px] font-semibold">
        PRO
      </div>
      <div className="flex items-center gap-1.5 pt-1.5">
        <Dot delay={0} />
        <Dot delay={0.15} />
        <Dot delay={0.3} />
        <span className="ml-2 text-sm text-muted-foreground">Thinking…</span>
      </div>
    </div>
  );
}

function Dot({ delay }: { delay: number }) {
  return (
    <motion.span
      className="h-1.5 w-1.5 rounded-full bg-tata-blue-2"
      animate={{ opacity: [0.3, 1, 0.3] }}
      transition={{ duration: 1.1, repeat: Infinity, delay }}
    />
  );
}

type ComposerProps = {
  input: string;
  setInput: (v: string) => void;
  onSubmit: () => void;
  onKeyDown: (e: React.KeyboardEvent<HTMLTextAreaElement>) => void;
  taRef: React.RefObject<HTMLTextAreaElement | null>;
  pending: boolean;
  variant?: "hero" | "docked";
};

function Composer({
  input,
  setInput,
  onSubmit,
  onKeyDown,
  taRef,
  pending,
  variant = "docked",
}: ComposerProps) {
  const disabled = pending || !input.trim();
  const wrapper =
    variant === "hero"
      ? "mx-auto w-full"
      : "border-t border-border bg-background px-4 py-4";

  return (
    <div className={wrapper}>
      <div className="mx-auto max-w-3xl">
        <div className="flex items-end gap-2 rounded-2xl border border-border bg-card px-3 py-2.5 shadow-[0_1px_2px_rgb(17_24_39_/_0.04),0_8px_24px_-8px_rgb(17_24_39_/_0.08)] focus-within:border-tata-blue-2 transition">
          <button
            type="button"
            aria-label="Attach"
            className="mb-1 shrink-0 rounded-md p-1.5 text-muted-foreground hover:bg-muted"
            onClick={() => toast("Attachments are not enabled in this build")}
          >
            <Paperclip className="h-4 w-4" />
          </button>
          <textarea
            ref={taRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={onKeyDown}
            rows={1}
            placeholder="Message Product Portfolio Agent..."
            className="min-h-[28px] max-h-56 flex-1 resize-none bg-transparent px-1 py-1.5 text-[15px] text-foreground placeholder:text-muted-foreground focus:outline-none"
            onInput={(e) => {
              const el = e.currentTarget;
              el.style.height = "auto";
              el.style.height = Math.min(el.scrollHeight, 224) + "px";
            }}
          />
          <button
            type="button"
            onClick={onSubmit}
            disabled={disabled}
            aria-label="Send message"
            className="mb-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-tata-blue text-white transition hover:bg-tata-indigo disabled:bg-muted disabled:text-muted-foreground"
          >
            <ArrowUp className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  );
}

function safeHostname(url: string) {
  try {
    return new URL(url).hostname;
  } catch {
    return url.slice(0, 32);
  }
}
