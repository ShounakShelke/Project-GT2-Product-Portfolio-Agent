import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Download as DownloadIcon,
  ExternalLink,
  RefreshCw,
  Trash2,
} from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { downloadText } from "@/lib/product-portfolio-api";
import { cn } from "@/lib/utils";
import type { ChatMessage } from "@/lib/workspace-context";

type MessageProps = {
  m: ChatMessage;
  isLast: boolean;
  onRegenerate: () => Promise<void>;
  isStreaming: boolean;
};

function Message({ m, isLast, onRegenerate, isStreaming }: MessageProps) {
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
      <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-tata-blue text-[11px] font-semibold text-white">
        PRO
      </div>
      <div className="min-w-0 flex-1">
        <div className="prose-chat text-[15px]">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {m.content || "..."}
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

        {m.report?.metrics && (
          <TokenUsagePanel metrics={m.report.metrics} />
        )}

        {m.content && (
          <div className="mt-2 flex items-center gap-2 opacity-0 transition group-hover:opacity-100">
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
                <DownloadIcon className="h-3 w-3" />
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

  function safeHostname(value: string) {
    try {
      return new URL(value).hostname;
    } catch {
      return value.slice(0, 32);
    }
  }

  return (
    <div className="rounded-lg border border-border bg-card p-3 text-xs">
      <div className="flex items-start justify-between gap-2">
        <div className="line-clamp-2 font-medium text-foreground">{title}</div>
        {source.official && (
          <span className="shrink-0 rounded-full bg-tata-blue/10 px-2 py-0.5 text-[10px] font-medium text-tata-blue">
            Official
          </span>
        )}
      </div>
      {source.snippet && (
        <p className="mt-1.5 line-clamp-2 text-muted-foreground">
          {source.snippet}
        </p>
      )}
      <div className="mt-2 flex items-center justify-between gap-2">
        {url ? (
          <a
            href={url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex truncate items-center gap-1 text-tata-blue hover:underline"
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

export type ConversationViewProps = {
  messages: ChatMessage[];
  isStreaming: boolean;
  onClear: () => void;
  onRegenerateLast: () => Promise<void>;
  className?: string;
};

export function ConversationView({
  messages,
  isStreaming,
  onClear,
  onRegenerateLast,
  className,
}: ConversationViewProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages, isStreaming]);

  return (
    <div className={cn("flex h-[calc(100vh-3rem)] flex-col", className)}>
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
            className="gap-1.5 text-muted-foreground hover:text-destructive"
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear
          </Button>
        </div>
      </div>

      <div ref={scrollRef} className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-3xl space-y-8 px-4 py-8">
          <AnimatePresence initial={false}>
            {messages.map((m) => (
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
            !messages[messages.length - 1]?.content && <ThinkingIndicator />}
        </div>
      </div>
    </div>
  );
}

function ThinkingIndicator() {
  return (
    <div className="flex gap-3">
      <div className="mt-0.5 flex h-7 w-7 items-center justify-center rounded-md bg-tata-blue text-[11px] font-semibold text-white">
        PRO
      </div>
      <div className="flex items-center gap-1.5 pt-1.5">
        <Dot delay={0} />
        <Dot delay={0.15} />
        <Dot delay={0.3} />
        <span className="ml-2 text-sm text-muted-foreground">Thinking...</span>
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

function TokenUsagePanel({ metrics }: { metrics: any }) {
  const [isOpen, setIsOpen] = useState(false);
  
  if (!metrics) return null;
  
  return (
    <div className="mt-4 overflow-hidden rounded-lg border border-border bg-card text-xs">
      <button 
        onClick={() => setIsOpen(!isOpen)} 
        className="flex w-full items-center justify-between bg-muted/50 px-3 py-2 hover:bg-muted"
      >
        <span className="flex items-center gap-2 font-medium text-muted-foreground">
          Token Usage & Metrics ({metrics.latencyMs || 0}ms)
        </span>
        {isOpen ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
      </button>
      {isOpen && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-3">
          <div>
            <div className="mb-1 text-[10px] uppercase tracking-wider text-muted-foreground">LLM Token Inputs</div>
            <div className="flex justify-between"><span>System</span><span>{metrics.systemInputTokens || 0}</span></div>
            <div className="flex justify-between"><span>User</span><span>{metrics.userInputTokens || 0}</span></div>
            <div className="flex justify-between"><span>Retrieval</span><span>{metrics.retrievalInputTokens || 0}</span></div>
            <div className="flex justify-between"><span>Graph DB</span><span>{metrics.kgInputTokens || 0}</span></div>
            <div className="mt-1 flex justify-between font-medium">
              <span>Total Input</span>
              <span>{(metrics.systemInputTokens || 0) + (metrics.userInputTokens || 0) + (metrics.retrievalInputTokens || 0) + (metrics.kgInputTokens || 0)}</span>
            </div>
          </div>
          <div>
            <div className="mb-1 text-[10px] uppercase tracking-wider text-muted-foreground">LLM Token Outputs & Cost</div>
            <div className="flex justify-between"><span>Output Tokens</span><span>{metrics.outputTokens || 0}</span></div>
            <div className="flex justify-between"><span>Tool Tokens</span><span>{metrics.toolOutputTokens || 0}</span></div>
            <div className="mt-1 flex justify-between font-medium"><span>Total Tokens</span><span>{metrics.totalTokens || 0}</span></div>
            <div className="mt-1 flex justify-between text-tata-blue"><span>Est. LLM Cost</span><span>${(metrics.estimatedCostUsd || 0).toFixed(5)}</span></div>
          </div>
          <div>
            <div className="mb-1 text-[10px] uppercase tracking-wider text-muted-foreground">WebSearch API</div>
            <div className="flex justify-between"><span>API Calls</span><span>{metrics.websearchApiCalls || 0}</span></div>
            <div className="flex justify-between"><span>Pages Scraped</span><span>{metrics.websearchPagesScraped || 0}</span></div>
            <div className="flex justify-between"><span>Websites Visited</span><span>{metrics.websearchWebsitesVisited || 0}</span></div>
            <div className="flex justify-between"><span>Provider</span><span>{metrics.websearchProvider || "N/A"}</span></div>
            <div className="mt-1 flex justify-between text-tata-blue"><span>Est. WebSearch Cost</span><span>${(metrics.websearchEstimatedCostUsd || 0).toFixed(5)}</span></div>
          </div>
        </div>
      )}
    </div>
  );
}
