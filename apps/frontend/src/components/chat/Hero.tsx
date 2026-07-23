import { motion } from "framer-motion";
import {
  Sparkles,
  Truck,
  BarChart3,
  Search,
  FileText,
  Zap,
  GitCompare,
} from "lucide-react";
export type { ChatbotVersion } from "./ModelSelector";
import { cn } from "@/lib/utils";

export type HeroProps = {
  chatbotVersion: ChatbotVersion;
  setChatbotVersion: (version: ChatbotVersion) => void;
  maxThinking: boolean;
  setMaxThinking: (enabled: boolean) => void;
  onStartChat: (prompt?: string) => void;
  className?: string;
};

const SUGGESTED_PROMPTS = [
  {
    icon: Truck,
    label: "Tata Motors CV Portfolio",
    prompt:
      "Give me the complete Tata Motors commercial vehicle portfolio with GVW, payload, and pricing.",
    color: "text-tata-blue",
    bg: "bg-tata-blue/8",
    border: "border-tata-blue/20",
  },
  {
    icon: GitCompare,
    label: "Compare OEMs",
    prompt:
      "Compare Tata Motors vs Ashok Leyland in the 12–25 tonne intermediate truck segment.",
    color: "text-tata-ev",
    bg: "bg-tata-ev/8",
    border: "border-tata-ev/20",
  },
  {
    icon: Zap,
    label: "EV Intelligence",
    prompt:
      "What electric commercial vehicles does Tata Motors offer? Include range, payload, and charging specs.",
    color: "text-tata-yellow",
    bg: "bg-tata-yellow/8",
    border: "border-tata-yellow/20",
  },
  {
    icon: BarChart3,
    label: "Procurement Analysis",
    prompt:
      "Which OEM is best suited for a 50-truck fleet for last-mile logistics in Tier-2 cities?",
    color: "text-tata-indigo",
    bg: "bg-tata-indigo/8",
    border: "border-tata-indigo/20",
  },
  {
    icon: Search,
    label: "Competitive Intel",
    prompt:
      "What are the upcoming commercial vehicle models from BharatBenz and Eicher for 2025–2026?",
    color: "text-tata-blue-2",
    bg: "bg-tata-blue-2/8",
    border: "border-tata-blue-2/20",
  },
  {
    icon: FileText,
    label: "Generate Report",
    prompt:
      "Generate a full portfolio intelligence report for Ashok Leyland including all segments.",
    color: "text-tata-blue",
    bg: "bg-tata-blue/8",
    border: "border-tata-blue/20",
  },
];

const USE_CASES = [
  "Fleet Procurement Decisions",
  "OEM Competitive Benchmarking",
  "GraphRAG Knowledge Queries",
  "Portfolio Report Generation",
  "EV Transition Planning",
  "Segment Analysis",
];

export function Hero({
  chatbotVersion,
  setChatbotVersion,
  maxThinking,
  setMaxThinking,
  onStartChat,
  className,
}: HeroProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-start min-h-screen px-4 pt-12 pb-32",
        className,
      )}
    >
      {/* Logo & Title */}
      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-tata-blue text-white shadow-lg shadow-tata-blue/25"
      >
        <Sparkles className="h-8 w-8" />
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, delay: 0.05 }}
        className="text-4xl md:text-5xl font-bold tracking-tight text-foreground text-center"
      >
        Product Portfolio Agent
      </motion.h1>

      <motion.p
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.1 }}
        className="mt-3 text-base md:text-lg text-muted-foreground text-center max-w-xl leading-relaxed"
      >
        Deep research · GraphRAG · Neo4j Knowledge Graph · 16-stage AI pipeline
        <br />
        <span className="text-sm">Tata Motors Digital AI Labs — GT2</span>
      </motion.p>

      {/* Use-case chips */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.65, delay: 0.15 }}
        className="mt-5 flex flex-wrap justify-center gap-2 max-w-2xl"
      >
        {USE_CASES.map((uc) => (
          <span
            key={uc}
            className="inline-flex items-center rounded-full border border-border bg-surface px-3 py-1 text-xs font-medium text-muted-foreground"
          >
            {uc}
          </span>
        ))}
      </motion.div>

      {/* Model selector */}
      {/* Removed ModelSelector from here since it's now in the fixed ChatInput */}

      {/* Suggested prompts */}
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.75, delay: 0.25 }}
        className="mt-10 w-full max-w-3xl"
      >
        <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground text-center">
          Suggested Queries
        </p>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {SUGGESTED_PROMPTS.map((item, i) => (
            <motion.button
              key={item.label}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.3 + i * 0.06 }}
              onClick={() => onStartChat(item.prompt)}
              className={cn(
                "group flex items-start gap-3 rounded-xl border p-3.5 text-left transition-all",
                "hover:shadow-md hover:-translate-y-0.5 active:translate-y-0",
                item.bg,
                item.border,
                "hover:border-opacity-60",
              )}
            >
              <span
                className={cn(
                  "mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg",
                  item.bg,
                  item.color,
                )}
              >
                <item.icon className="h-4 w-4" />
              </span>
              <div className="min-w-0">
                <div
                  className={cn(
                    "text-xs font-semibold mb-1 uppercase tracking-wide",
                    item.color,
                  )}
                >
                  {item.label}
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed line-clamp-2">
                  {item.prompt}
                </p>
              </div>
            </motion.button>
          ))}
        </div>
      </motion.div>
    </div>
  );
}
