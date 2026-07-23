import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useWorkspace } from "@/lib/workspace-context";
import { Hero } from "@/components/chat/Hero";
import { ChatInput } from "@/components/chat/ChatInput";
import { Button } from "@/components/ui/button";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";
import {
  Copy,
  Check,
  Download,
  RefreshCw,
  ExternalLink,
  Trash2,
} from "lucide-react";
import { downloadText } from "@/lib/product-portfolio-api";
import { toast } from "sonner";

export const Route = createFileRoute("/")(({
  component: Index,
}));

function Index() {
  const [input, setInput] = useState("");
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
    stopStreaming,
  } = useWorkspace();

  const hasChat = messages.length > 0;

  async function submit(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isStreaming) return;
    setInput("");
    try {
      await sendMessage(trimmed, {
        model_version: chatbotVersion,
        max_thinking: maxThinking,
      });
    } catch (error) {
      console.error("Request failed:", error);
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

  function onRegenerateLast() {
    regenerateLast();
  }

  /** Called when user clicks a suggested prompt on the Hero */
  function onStartChat(prompt?: string) {
    if (prompt) {
      submit(prompt);
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
      className="min-h-screen"
    >
      {hasChat ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          {/* Conversation View */}
          <div className="flex h-screen flex-col">
            <div className="flex items-center justify-between border-b border-border px-4 py-2">
              <div className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
                TMD-AI
              </div>
              <div className="flex items-center gap-1">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={onClear}
                  disabled={isStreaming}
                  className="text-muted-foreground hover:text-destructive gap-1 h-7 px-2 text-xs"
                >
                  <Trash2 className="h-3 w-3" />
                  Clear
                </Button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto">
              <div className="mx-auto max-w-3xl px-4 py-4 space-y-6">
                <AnimatePresence initial={false}>
                  {messages
                    .filter((m) => !(isStreaming && m.role === "assistant" && !m.content))
                    .map((m) => (
                    <Message
                      key={m.id}
                      m={m}
                      isLast={m.id === messages[messages.length - 1]?.id}
                      onRegenerate={onRegenerateLast}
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

            <div className="border-t border-border bg-background px-3 py-2">
              <div className="mx-auto max-w-3xl">
                <ChatInput
                  input={input}
                  setInput={setInput}
                  onSubmit={() => submit(input)}
                  onKeyDown={onKeyDown}
                  chatbotVersion={chatbotVersion}
                  setChatbotVersion={setChatbotVersion}
                  maxThinking={maxThinking}
                  setMaxThinking={setMaxThinking}
                  isStreaming={isStreaming}
                  onStop={stopStreaming}
                />
              </div>
            </div>
          </div>
        </motion.div>
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          {/* Hero/Homepage View */}
          <Hero
            chatbotVersion={chatbotVersion}
            setChatbotVersion={setChatbotVersion}
            maxThinking={maxThinking}
            setMaxThinking={setMaxThinking}
            onStartChat={onStartChat}
          />

          {/* Chat Input */}
          <div className="sticky bottom-0 z-30 bg-background/90 backdrop-blur border-t border-border px-3 py-2 w-full">
            <div className="mx-auto max-w-3xl">
              <ChatInput
                input={input}
                setInput={setInput}
                onSubmit={() => submit(input)}
                onKeyDown={onKeyDown}
                chatbotVersion={chatbotVersion}
                setChatbotVersion={setChatbotVersion}
                maxThinking={maxThinking}
                setMaxThinking={setMaxThinking}
                isStreaming={isStreaming}
                onStop={stopStreaming}
              />
            </div>
          </div>
        </motion.div>
      )}
    </motion.div>
  );
}

// ── Inline Message component ────────────────────────────────────────────────

const MODE_COLORS: Record<string, string> = {
  Portfolio_V1:     "bg-slate-100 text-slate-700 border-slate-300 dark:bg-slate-800 dark:text-slate-300",
  Portfolio_V1_MAX: "bg-blue-100 text-blue-700 border-blue-300 dark:bg-blue-900 dark:text-blue-200",
  Portfolio_V2:     "bg-violet-100 text-violet-700 border-violet-300 dark:bg-violet-900 dark:text-violet-200",
  Portfolio_V2_MAX: "bg-amber-100 text-amber-800 border-amber-300 dark:bg-amber-900 dark:text-amber-200",
};

const MODEL_LABELS: Record<string, string> = {
  Portfolio_V1:     "V1 · Fast",
  Portfolio_V1_MAX: "V1 MAX · Structured",
  Portfolio_V2:     "V2 · Professional",
  Portfolio_V2_MAX: "V2 MAX · Executive",
};

function ModelBadge({
  modelVersion,
  maxThinking,
}: {
  modelVersion?: string;
  maxThinking?: boolean;
}) {
  if (!modelVersion) return null;
  const label = MODEL_LABELS[modelVersion] ?? modelVersion;
  const colorClass = MODE_COLORS[modelVersion] ?? "bg-muted/50 text-muted-foreground border-border/60";
  return (
    <div className="mt-3 flex items-center gap-2">
      <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[10px] font-semibold ${colorClass}`}>
        {label}
      </span>
      {maxThinking && (
        <span className="inline-flex items-center gap-1 rounded-full border border-tata-blue/30 bg-tata-blue/10 px-2 py-0.5 text-[10px] font-medium text-tata-blue">
          ✦ Max Thinking
        </span>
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
  onRegenerate: () => void;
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
        <div className="max-w-[80%] rounded-2xl bg-tata-blue px-4 py-2.5 text-sm text-white shadow-sm">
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
      <div className="mt-0.5 flex h-7 w-12 shrink-0 items-center justify-center rounded-md bg-tata-blue text-white text-[10px] font-semibold">
        TMD-AI
      </div>
      <div className="min-w-0 flex-1">
        {/* Answer body — full rich renderer */}
        <MarkdownRenderer content={m.content || "…"} />

        {/* Sources — clean ✓ list */}
        {m.report?.sources && m.report.sources.length > 0 && (
          <div className="mt-5 rounded-xl border bg-muted/40 p-4">
            <p className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground mb-3">
              Sources
            </p>
            <ul className="space-y-2">
              {m.report.sources.slice(0, 8).map(
                (
                  source: { url?: string; title?: string; official?: boolean; snippet?: string | null; evidenceCount?: number },
                  index: number,
                ) => (
                  <SourceCard key={`${source.url}-${index}`} source={source} />
                ),
              )}
            </ul>
          </div>
        )}

        {/* Model badge */}
        <ModelBadge modelVersion={m.modelVersion} maxThinking={m.maxThinking} />

        {/* Action buttons */}
        {m.content && (
          <div className="mt-2 flex items-center gap-3 opacity-0 group-hover:opacity-100 transition-opacity duration-150">
            <button
              onClick={() => {
                navigator.clipboard.writeText(m.content);
                setCopied(true);
                setTimeout(() => setCopied(false), 1200);
              }}
              className="inline-flex items-center gap-1 text-[11px] text-muted-foreground hover:text-foreground transition-colors"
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
                  const filename = `tmdai_report_${new Date().toISOString().slice(0, 10)}.md`;
                  downloadText(m.content, filename);
                  toast.success("Report downloaded");
                }}
                className="inline-flex items-center gap-1 text-[11px] text-muted-foreground hover:text-foreground transition-colors"
              >
                <Download className="h-3 w-3" />
                Download
              </button>
            )}
            {isLast && (
              <button
                onClick={() => onRegenerate()}
                disabled={isStreaming}
                className="inline-flex items-center gap-1 text-[11px] text-muted-foreground hover:text-foreground disabled:opacity-40 transition-colors"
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
    <li className="flex items-start gap-2 text-sm">
      <span className="mt-0.5 font-bold text-green-500 shrink-0">✓</span>
      <div className="min-w-0 flex-1">
        {url ? (
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="font-medium text-primary hover:underline underline-offset-4 truncate block"
          >
            {title}
          </a>
        ) : (
          <span className="font-medium text-foreground">{title}</span>
        )}
        {source.official && (
          <span className="ml-2 inline-flex items-center rounded-full bg-tata-blue/10 px-1.5 py-0.5 text-[9px] font-semibold text-tata-blue uppercase tracking-wide">
            Official
          </span>
        )}
      </div>
    </li>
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

function safeHostname(url: string) {
  try {
    return new URL(url).hostname;
  } catch {
    return url.slice(0, 32);
  }
}
