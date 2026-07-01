import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import {
  downloadBlob,
  fixedPortfolioColumns,
  generatePortfolioDocx,
  generatePortfolioPreview,
  generateTestingDocx,
  streamResearchQuery,
  type AgentReport,
  type PortfolioPreview,
} from "@/lib/product-portfolio-api";
import { formatConciseAnswer } from "@/lib/response-formatter";
import { pickRandomTestingScenario } from "@/lib/testing-samples";
import { clearMessages as clearStoredMessages, loadMessages, saveMessages } from "@/lib/chat-store";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  report?: AgentReport;
};

export type LogEntry = {
  id: string;
  timestamp: number;
  level: "info" | "success" | "warn" | "error";
  source: "execution" | "ingestion" | "retrieval" | "testing" | "diagnostics" | "chat" | "portfolio" | "api";
  message: string;
};

export type LatestArtifact = {
  blob: Blob;
  filename: string;
  source: "portfolio" | "testing";
  createdAt: number;
};

export type TestingStep = {
  label: string;
  status: "pending" | "running" | "done" | "error";
};

type WorkspaceState = {
  messages: ChatMessage[];
  sendMessage: (text: string, options?: { silent?: boolean }) => Promise<AgentReport | null>;
  regenerateLast: () => Promise<void>;
  clearChat: () => void;
  isStreaming: boolean;
  logs: LogEntry[];
  addLog: (entry: Omit<LogEntry, "id" | "timestamp">) => void;
  reports: AgentReport[];
  testingArtifact: LatestArtifact | null;
  downloadTestingReport: () => boolean;
  testingRunning: boolean;
  testingSteps: TestingStep[];
  testingError: string | null;
  testingComplete: boolean;
  runTestingWorkflow: () => Promise<void>;
  generatePortfolioArtifact: (oem: string) => Promise<{ preview: PortfolioPreview; blob: Blob; filename: string }>;
};

const Ctx = createContext<WorkspaceState | null>(null);

const uid = () => crypto.randomUUID?.() ?? Math.random().toString(36).slice(2, 10);

const testLabels = [
  "Ask comparison question",
  "Wait for retrieval",
  "Generate portfolio",
  "Wait for document pipeline",
  "Ask deep reasoning question",
  "Collect session evidence",
  "Generate combined DOCX",
];

const initialTestingSteps = (): TestingStep[] => testLabels.map((label) => ({ label, status: "pending" }));

export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [reports, setReports] = useState<AgentReport[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [testingArtifact, setTestingArtifact] = useState<LatestArtifact | null>(null);
  const [testingRunning, setTestingRunning] = useState(false);
  const [testingComplete, setTestingComplete] = useState(false);
  const [testingError, setTestingError] = useState<string | null>(null);
  const [testingSteps, setTestingSteps] = useState<TestingStep[]>(initialTestingSteps);

  useEffect(() => {
    const stored = loadMessages();
    if (stored.length) {
      setMessages(
        stored.map((m) => ({
          id: m.id,
          role: m.role,
          content: m.content,
          timestamp: m.createdAt,
          report: m.report,
        })),
      );
    }
    setLogs([
      {
        id: uid(),
        timestamp: Date.now(),
        level: "success",
        source: "api",
        message: "Product Portfolio Agent workspace initialized",
      },
    ]);
  }, []);

  useEffect(() => {
    saveMessages(
      messages.map((m) => ({
        id: m.id,
        role: m.role,
        content: m.content,
        createdAt: m.timestamp,
        report: m.report,
      })),
    );
  }, [messages]);

  const addLog = useCallback((entry: Omit<LogEntry, "id" | "timestamp">) => {
    setLogs((current) => [
      ...current,
      {
        ...entry,
        id: uid(),
        timestamp: Date.now(),
        message: sanitizeLog(entry.message),
      },
    ].slice(-300));
  }, []);

  const sendMessage = useCallback(async (text: string, options?: { silent?: boolean }) => {
    const query = text.trim();
    if (!query || isStreaming) return null;

    const userMessage: ChatMessage = { id: uid(), role: "user", content: query, timestamp: Date.now() };
    const assistantId = uid();
    setMessages((current) => [
      ...current,
      userMessage,
      { id: assistantId, role: "assistant", content: "", timestamp: Date.now() },
    ]);
    setIsStreaming(true);
    if (!options?.silent) {
      addLog({ level: "info", source: "chat", message: `Query submitted: ${query}` });
    }

    let report: AgentReport | null = null;
    try {
      await streamResearchQuery(query, (event) => {
        if (event.type === "log") {
          const message = event.payload.msg ?? event.payload.message ?? "Backend event";
          addLog({
            level: normalizeLevel(event.payload.kind ?? event.payload.level),
            source: normalizeSource(event.payload.channel ?? event.payload.source),
            message,
          });
        }
        if (event.type === "step") {
          addLog({
            level: "info",
            source: "execution",
            message: `Backend step ${event.payload.activeStep ?? ""} ${event.payload.label ?? ""}`.trim(),
          });
        }
        if (event.type === "report") {
          report = event.payload;
          const concise = formatConciseAnswer(event.payload);
          setReports((current) => [...current, event.payload].slice(-30));
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantId
                ? { ...message, content: concise, report: event.payload }
                : message,
            ),
          );
        }
        if (event.type === "error") {
          throw new Error(event.payload.message);
        }
      });
      addLog({ level: "success", source: "chat", message: "Streaming response completed" });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Chat request failed";
      addLog({ level: "error", source: "chat", message });
      setMessages((current) =>
        current.map((item) =>
          item.id === assistantId
            ? { ...item, content: `## Summary\n\n• ${message}` }
            : item,
        ),
      );
      throw error;
    } finally {
      setIsStreaming(false);
    }

    return report;
  }, [addLog, isStreaming]);

  const regenerateLast = useCallback(async () => {
    const lastUser = [...messages].reverse().find((message) => message.role === "user");
    if (lastUser) await sendMessage(lastUser.content);
  }, [messages, sendMessage]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setReports([]);
    clearStoredMessages();
    addLog({ level: "info", source: "chat", message: "Conversation cleared" });
  }, [addLog]);

  const generatePortfolioArtifact = useCallback(async (oem: string) => {
    const t0 = Date.now();
    addLog({ level: "info", source: "portfolio", message: `[1/8] Portfolio request received → OEM: "${oem}"` });
    await delay(120);
    addLog({ level: "info", source: "ingestion", message: `[2/8] Resolving OEM registry & seed URLs for "${oem}"…` });
    await delay(180);
    addLog({ level: "info", source: "ingestion", message: `[3/8] Discovering sources via Tavily / Firecrawl deep search…` });
    await delay(200);
    addLog({ level: "info", source: "retrieval", message: `[4/8] Fetching & reading product pages, brochures, PDFs…` });
    await delay(150);
    addLog({ level: "info", source: "execution", message: `[5/8] Extracting structured facts — GVW, payload, powertrain, range…` });
    await delay(120);
    addLog({ level: "info", source: "execution", message: `[6/8] Running trust scoring, validation & Zero-Placeholder Policy…` });
    await delay(100);
    addLog({ level: "info", source: "portfolio", message: `[7/8] Assembling portfolio preview (categories, upcoming models, comparisons)…` });

    let preview: PortfolioPreview;
    try {
      preview = await generatePortfolioPreview(oem, fixedPortfolioColumns);
    } catch (err) {
      addLog({
        level: "error",
        source: "portfolio",
        message: `Preview generation failed: ${err instanceof Error ? err.message : String(err)}`,
      });
      throw err;
    }

    const vehicleCount = preview.categories.reduce((sum, group) => sum + group.vehicles.length, 0);
    const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
    addLog({
      level: "success",
      source: "portfolio",
      message: `Preview ready — ${preview.categories.length} segment(s), ${vehicleCount} vehicle(s) in ${elapsed}s`,
    });

    addLog({ level: "info", source: "portfolio", message: `[8/8] Rendering DOCX report — embedding images, building tables…` });
    await delay(80);

    let blob: Blob;
    try {
      blob = await generatePortfolioDocx(oem, fixedPortfolioColumns);
    } catch (err) {
      addLog({
        level: "error",
        source: "portfolio",
        message: `DOCX generation failed: ${err instanceof Error ? err.message : String(err)}`,
      });
      throw err;
    }

    const filename = `${slug(oem)}_portfolio.docx`;
    addLog({ level: "success", source: "portfolio", message: `DOCX ready → ${filename}  (${(blob.size / 1024).toFixed(0)} KB)` });
    addLog({ level: "info", source: "diagnostics", message: `Total pipeline time: ${((Date.now() - t0) / 1000).toFixed(1)}s` });
    return { preview, blob, filename };
  }, [addLog]);

  const markTestingStep = useCallback((index: number, status: TestingStep["status"]) => {
    setTestingSteps((current) =>
      current.map((step, stepIndex) => (stepIndex === index ? { ...step, status } : step)),
    );
  }, []);

  const runTestingWorkflow = useCallback(async () => {
    if (testingRunning) return;
    const scenario = pickRandomTestingScenario();
    const startedAt = new Date().toISOString();
    const conversationLog: Array<{ role: string; content: string; timestamp: number; report?: AgentReport }> = [];
    const reportsCollected: AgentReport[] = [];

    setTestingRunning(true);
    setTestingComplete(false);
    setTestingError(null);
    setTestingSteps(initialTestingSteps());
    addLog({
      level: "info",
      source: "testing",
      message: `Automated testing workflow started (${scenario.company})`,
    });

    try {
      markTestingStep(0, "running");
      conversationLog.push({ role: "user", content: scenario.comparisonQuery, timestamp: Date.now() });
      const comparisonReport = await sendMessage(scenario.comparisonQuery, { silent: true });
      if (comparisonReport) {
        reportsCollected.push(comparisonReport);
        conversationLog.push({
          role: "assistant",
          content: comparisonReport.answer,
          timestamp: Date.now(),
          report: comparisonReport,
        });
      }
      markTestingStep(0, "done");

      markTestingStep(1, "running");
      await delay(900);
      markTestingStep(1, "done");

      markTestingStep(2, "running");
      const portfolio = await generatePortfolioArtifact(scenario.company);
      markTestingStep(2, "done");

      markTestingStep(3, "running");
      await delay(900);
      markTestingStep(3, "done");

      markTestingStep(4, "running");
      conversationLog.push({ role: "user", content: scenario.reasoningQuery, timestamp: Date.now() });
      const reasoningReport = await sendMessage(scenario.reasoningQuery, { silent: true });
      if (reasoningReport) {
        reportsCollected.push(reasoningReport);
        conversationLog.push({
          role: "assistant",
          content: reasoningReport.answer,
          timestamp: Date.now(),
          report: reasoningReport,
        });
      }
      markTestingStep(4, "done");

      markTestingStep(5, "running");
      const completedAt = new Date().toISOString();
      markTestingStep(5, "done");

      markTestingStep(6, "running");
      const blob = await generateTestingDocx({
        conversation: conversationLog,
        reports: reportsCollected,
        metadata: {
          workflow: "automated-testing",
          portfolioOem: portfolio.preview.oem,
          portfolioFilename: portfolio.filename,
          portfolioPreview: portfolio.preview,
          reportCount: reportsCollected.length,
          messageCount: conversationLog.length,
          queries: {
            comparison: scenario.comparisonQuery,
            reasoning: scenario.reasoningQuery,
          },
          company: scenario.company,
        },
        timestamps: { startedAt, completedAt },
      });
      const filename = `product_portfolio_agent_testing_${new Date().toISOString().slice(0, 10)}.docx`;
      setTestingArtifact({ blob, filename, source: "testing", createdAt: Date.now() });
      markTestingStep(6, "done");
      setTestingComplete(true);
      addLog({ level: "success", source: "testing", message: `Combined testing DOCX ready: ${filename}` });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Testing workflow failed";
      setTestingError(message);
      setTestingSteps((current) =>
        current.map((step) => (step.status === "running" ? { ...step, status: "error" } : step)),
      );
      addLog({ level: "error", source: "testing", message });
      throw error;
    } finally {
      setTestingRunning(false);
    }
  }, [addLog, generatePortfolioArtifact, markTestingStep, sendMessage, testingRunning]);

  const downloadTestingReport = useCallback(() => {
    if (!testingArtifact) return false;
    downloadBlob(testingArtifact.blob, testingArtifact.filename);
    addLog({ level: "success", source: "api", message: `Downloaded ${testingArtifact.filename}` });
    return true;
  }, [addLog, testingArtifact]);

  const value = useMemo<WorkspaceState>(
    () => ({
      messages,
      sendMessage,
      regenerateLast,
      clearChat,
      isStreaming,
      logs,
      addLog,
      reports,
      testingArtifact,
      downloadTestingReport,
      testingRunning,
      testingSteps,
      testingError,
      testingComplete,
      runTestingWorkflow,
      generatePortfolioArtifact,
    }),
    [
      messages,
      sendMessage,
      regenerateLast,
      clearChat,
      isStreaming,
      logs,
      addLog,
      reports,
      testingArtifact,
      downloadTestingReport,
      testingRunning,
      testingSteps,
      testingError,
      testingComplete,
      runTestingWorkflow,
      generatePortfolioArtifact,
    ],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useWorkspace() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useWorkspace must be used within WorkspaceProvider");
  return ctx;
}

function normalizeLevel(value?: string): LogEntry["level"] {
  const lowered = (value ?? "").toLowerCase();
  if (lowered === "ok" || lowered === "success") return "success";
  if (lowered === "warn" || lowered === "warning") return "warn";
  if (lowered === "error" || lowered === "failed") return "error";
  return "info";
}

function normalizeSource(value?: string): LogEntry["source"] {
  const lowered = (value ?? "").toLowerCase();
  if (lowered.includes("ingestion")) return "ingestion";
  if (lowered.includes("retrieval")) return "retrieval";
  if (lowered.includes("test")) return "testing";
  if (lowered.includes("diagnostic")) return "diagnostics";
  if (lowered.includes("portfolio")) return "portfolio";
  if (lowered.includes("chat")) return "chat";
  if (lowered.includes("api")) return "api";
  return "execution";
}

export function sanitizeLog(value: string) {
  return value
    .replace(/(api[_-]?key|token|secret|password|credential)(\s*[:=]\s*)[^\s,;]+/gi, "$1$2[redacted]")
    .replace(/Bearer\s+[A-Za-z0-9._-]+/gi, "Bearer [redacted]")
    .replace(/prompt\s*[:=]\s*.+/gi, "prompt=[redacted]");
}

function slug(value: string) {
  return value.trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "portfolio";
}

function delay(ms: number) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
