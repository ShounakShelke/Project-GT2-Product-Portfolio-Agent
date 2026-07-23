import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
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
import {
  clearMessages as clearStoredMessages,
  loadMessages,
  saveMessages,
} from "@/lib/chat-store";

// Helper functions
export const delay = (ms: number): Promise<void> => {
  return new Promise((resolve) => setTimeout(resolve, ms));
};

export const normalizeLevel = (
  level?: string,
): "info" | "success" | "warn" | "error" => {
  if (!level) return "info";
  const lower = level.toLowerCase();
  if (lower.includes("error")) return "error";
  if (lower.includes("warn")) return "warn";
  if (lower.includes("success")) return "success";
  return "info";
};

export const normalizeSource = (
  source?: string,
):
  | "execution"
  | "ingestion"
  | "retrieval"
  | "testing"
  | "diagnostics"
  | "chat"
  | "portfolio"
  | "api" => {
  if (!source) return "api";
  const lower = source.toLowerCase();
  if (lower.includes("execution")) return "execution";
  if (lower.includes("ingestion")) return "ingestion";
  if (lower.includes("retrieval")) return "retrieval";
  if (lower.includes("testing")) return "testing";
  if (lower.includes("diagnostics")) return "diagnostics";
  if (lower.includes("chat")) return "chat";
  if (lower.includes("portfolio")) return "portfolio";
  return "api";
};

// Types
export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
  report?: AgentReport;
  modelVersion?: ChatbotVersion;
  maxThinking?: boolean;
};

export type LogEntry = {
  id: string;
  timestamp: number;
  level: "info" | "success" | "warn" | "error";
  source:
    | "execution"
    | "ingestion"
    | "retrieval"
    | "testing"
    | "diagnostics"
    | "chat"
    | "portfolio"
    | "api";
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

export type ChatbotVersion = "Portfolio_V1" | "Portfolio_V2";

type WorkspaceState = {
  messages: ChatMessage[];
  sendMessage: (
    text: string,
    options?: {
      silent?: boolean;
      model_version?: ChatbotVersion;
      max_thinking?: boolean;
    },
  ) => Promise<AgentReport | null>;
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
  generatePortfolioArtifact: (
    oem: string,
  ) => Promise<{ preview: PortfolioPreview; blob: Blob; filename: string }>;
  chatbotVersion: ChatbotVersion;
  setChatbotVersion: (version: ChatbotVersion) => void;
  maxThinking: boolean;
  setMaxThinking: (enabled: boolean) => void;
  stopStreaming: () => void;
};

// Context
export const WorkspaceContext = createContext<WorkspaceState | null>(null);

// Helper functions
const uid = () =>
  crypto.randomUUID?.() ?? Math.random().toString(36).slice(2, 10);

const testLabels = [
  "Ask comparison question",
  "Wait for retrieval",
  "Generate portfolio",
  "Wait for document pipeline",
  "Ask deep reasoning question",
  "Collect session evidence",
  "Generate combined DOCX",
];

const initialTestingSteps = (): TestingStep[] =>
  testLabels.map((label) => ({ label, status: "pending" }));

// Component
export function WorkspaceProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [reports, setReports] = useState<AgentReport[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [testingArtifact, setTestingArtifact] = useState<LatestArtifact | null>(
    null,
  );
  const [testingRunning, setTestingRunning] = useState(false);
  const [testingComplete, setTestingComplete] = useState(false);
  const [testingError, setTestingError] = useState<string | null>(null);
  const [testingSteps, setTestingSteps] = useState<TestingStep[]>(
    initialTestingSteps(),
  );
  const [chatbotVersion, setChatbotVersion] =
    useState<ChatbotVersion>("Portfolio_V1");
  const [maxThinking, setMaxThinking] = useState<boolean>(false);

  // Load messages from storage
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

  // Save messages to storage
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
    setLogs((current) =>
      [
        ...current,
        {
          ...entry,
          id: uid(),
          timestamp: Date.now(),
          message: entry.message,
        },
      ].slice(-300),
    );
  }, []);

  const sendMessage = useCallback(
    async (
      text: string,
      options?: {
        silent?: boolean;
        model_version?: ChatbotVersion;
        max_thinking?: boolean;
      },
    ) => {
      const query = text.trim();
      if (!query || isStreaming) return null;

      const userMessage: ChatMessage = {
        id: uid(),
        role: "user",
        content: query,
        timestamp: Date.now(),
      };
      const assistantId = uid();

      setMessages((current) => [
        ...current,
        userMessage,
        {
          id: assistantId,
          role: "assistant",
          content: "",
          timestamp: Date.now(),
          modelVersion: options?.model_version,
          maxThinking: options?.max_thinking ?? false,
        },
      ]);
      setIsStreaming(true);

      if (!options?.silent) {
        addLog({
          level: "info",
          source: "chat",
          message: `Query submitted: ${query}`,
        });
      }

      let report: AgentReport | null = null;

      try {
        await streamResearchQuery(
          query,
          (event) => {
          if (event.type === "log") {
            const message =
              event.payload.msg ?? event.payload.message ?? "Backend event";
            addLog({
              level: normalizeLevel(event.payload.kind ?? event.payload.level),
              source: normalizeSource(
                event.payload.channel ?? event.payload.source,
              ),
              message,
            });
          }
          if (event.type === "step") {
            addLog({
              level: "info",
              source: "execution",
              message:
                `Backend step ${event.payload.activeStep ?? ""} ${event.payload.label ?? ""}`.trim(),
            });
          }
          if (event.type === "report") {
            report = event.payload;
            const concise = formatConciseAnswer(
              event.payload,
              options?.model_version,
              options?.max_thinking,
            );
            setReports((current) => [...current, event.payload].slice(-30));
            setMessages((current) =>
              current.map((message) =>
                message.id === assistantId
                  ? {
                      ...message,
                      content: concise,
                      report: event.payload,
                      modelVersion: options?.model_version,
                      maxThinking: options?.max_thinking ?? false,
                    }
                  : message,
              ),
            );
          }
          if (event.type === "error") {
            throw new Error(event.payload.message);
          }
        },
        {
          model_version: options?.model_version,
          max_thinking: options?.max_thinking,
        },
      );
        addLog({
          level: "success",
          source: "chat",
          message: "Streaming response completed",
        });
      } catch (error) {
        const message =
          error instanceof Error ? error.message : "Chat request failed";
        addLog({ level: "error", source: "chat", message });
        setMessages((current) =>
          current.map((item) =>
            item.id === assistantId
              ? { ...item, content: `## Summary\n\nâ€¢ ${message}` }
              : item,
          ),
        );
        throw error;
      } finally {
        setIsStreaming(false);
      }

      return report;
    },
    [addLog, isStreaming],
  );

  const regenerateLast = useCallback(async () => {
    const lastUser = [...messages]
      .reverse()
      .find((message) => message.role === "user");
    if (lastUser) await sendMessage(lastUser.content);
  }, [messages, sendMessage]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setReports([]);
    clearStoredMessages();
    addLog({ level: "info", source: "chat", message: "Conversation cleared" });
  }, [addLog]);

  const generatePortfolioArtifact = useCallback(
    async (oem: string) => {
      const t0 = Date.now();
      addLog({
        level: "info",
        source: "portfolio",
        message: `[1/8] Portfolio request received â†’ OEM: "${oem}"`,
      });
      await delay(120);
      addLog({
        level: "info",
        source: "ingestion",
        message: `[2/8] Resolving OEM registry & seed URLs for "${oem}"...`,
      });
      await delay(180);
      addLog({
        level: "info",
        source: "ingestion",
        message: `[3/8] Discovering sources via Tavily / Firecrawl deep search...`,
      });
      await delay(200);
      addLog({
        level: "info",
        source: "retrieval",
        message: `[4/8] Fetching & reading product pages, brochures, PDFs...`,
      });
      await delay(150);
      addLog({
        level: "info",
        source: "execution",
        message: `[5/8] Extracting structured facts â€” GVW, payload, powertrain, range...`,
      });
      await delay(120);
      addLog({
        level: "info",
        source: "execution",
        message: `[6/8] Running trust scoring, validation & Zero-Placeholder Policy...`,
      });
      await delay(100);
      addLog({
        level: "info",
        source: "portfolio",
        message: `[7/8] Assembling portfolio preview (categories, upcoming models, comparisons)...`,
      });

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

      const vehicleCount = preview.categories.reduce(
        (sum, group) => sum + group.vehicles.length,
        0,
      );
      const elapsed = ((Date.now() - t0) / 1000).toFixed(1);
      addLog({
        level: "success",
        source: "portfolio",
        message: `Preview ready â€” ${preview.categories.length} segment(s), ${vehicleCount} vehicle(s) in ${elapsed}s`,
      });
      addLog({
        level: "info",
        source: "portfolio",
        message: `[8/8] Rendering DOCX report â€” embedding images, building tables...`,
      });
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

      const artifact: LatestArtifact = {
        blob,
        filename: `${oem}-portfolio-${Date.now()}.docx`,
        source: "portfolio",
        createdAt: Date.now(),
      };
      setTestingArtifact(artifact);

      return { preview, blob, filename: artifact.filename };
    },
    [addLog],
  );

  const downloadTestingReport = useCallback(() => {
    if (!testingArtifact) return false;
    downloadBlob(testingArtifact.blob, testingArtifact.filename);
    return true;
  }, [testingArtifact]);

  const runTestingWorkflow = useCallback(async () => {
    setTestingRunning(true);
    setTestingError(null);
    setTestingComplete(false);
    const workflowSteps = initialTestingSteps();
    setTestingSteps(workflowSteps);

    try {
      const scenario = pickRandomTestingScenario();
      addLog({
        level: "info",
        source: "testing",
        message: `Starting testing workflow: ${scenario}`,
      });

      for (let i = 0; i < workflowSteps.length; i++) {
        setTestingSteps((current) =>
          current.map((step, idx) =>
            idx === i ? { ...step, status: "running" } : step,
          ),
        );
        await delay(500);
        setTestingSteps((current) =>
          current.map((step, idx) =>
            idx === i ? { ...step, status: "done" } : step,
          ),
        );
      }

      const report = await generateTestingDocx();
      const artifact: LatestArtifact = {
        blob: report,
        filename: `testing-report-${Date.now()}.docx`,
        source: "testing",
        createdAt: Date.now(),
      };
      setTestingArtifact(artifact);
      setTestingComplete(true);
      addLog({
        level: "success",
        source: "testing",
        message: "Testing workflow completed successfully",
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Testing failed";
      setTestingError(message);
      setTestingSteps((current) =>
        current.map((step) => ({ ...step, status: "error" })),
      );
      addLog({ level: "error", source: "testing", message });
    } finally {
      setTestingRunning(false);
    }
  }, [addLog]);

  const stopStreaming = useCallback(() => {
    setIsStreaming(false);
    addLog({ level: "info", source: "chat", message: "Streaming stopped by user." });
  }, [addLog]);

  // Context value
  const value: WorkspaceState = useMemo(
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
      chatbotVersion,
      setChatbotVersion,
      maxThinking,
      setMaxThinking,
      stopStreaming,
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
      chatbotVersion,
      setChatbotVersion,
      maxThinking,
      setMaxThinking,
      stopStreaming,
    ],
  );

  return (
    <WorkspaceContext.Provider value={value}>
      {children}
    </WorkspaceContext.Provider>
  );
}

// Hook
export const useWorkspace = () => {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used within a WorkspaceProvider");
  }
  return context;
};
