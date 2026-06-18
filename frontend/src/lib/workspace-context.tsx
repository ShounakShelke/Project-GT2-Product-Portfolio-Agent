import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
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

export type PanelId = "chat" | "portfolio" | null;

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
  activePanel: PanelId;
  setActivePanel: (panel: PanelId) => void;
  togglePanel: (panel: Exclude<PanelId, null>) => void;
  logVisible: boolean;
  setLogVisible: (value: boolean) => void;
  toggleLog: () => void;
  canGoBack: boolean;
  canGoForward: boolean;
  goBack: () => void;
  goForward: () => void;
  messages: ChatMessage[];
  sendMessage: (text: string, options?: { silentOpen?: boolean }) => Promise<AgentReport | null>;
  regenerateLast: () => Promise<void>;
  clearChat: () => void;
  isStreaming: boolean;
  logs: LogEntry[];
  addLog: (entry: Omit<LogEntry, "id" | "timestamp">) => void;
  reports: AgentReport[];
  latestArtifact: LatestArtifact | null;
  setLatestArtifact: (artifact: LatestArtifact | null) => void;
  downloadLatest: () => boolean;
  testingRunning: boolean;
  testingSteps: TestingStep[];
  testingError: string | null;
  testingComplete: boolean;
  runTestingWorkflow: () => Promise<void>;
  generatePortfolioArtifact: (oem: string) => Promise<{ preview: PortfolioPreview; blob: Blob; filename: string }>;
};

const Ctx = createContext<WorkspaceState | null>(null);

const HISTORY_KEY = "ppa.chat.history.v1";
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
  const [activePanel, setActivePanelState] = useState<PanelId>(null);
  const [logVisible, setLogVisible] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [reports, setReports] = useState<AgentReport[]>([]);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [latestArtifact, setLatestArtifact] = useState<LatestArtifact | null>(null);
  const [testingRunning, setTestingRunning] = useState(false);
  const [testingComplete, setTestingComplete] = useState(false);
  const [testingError, setTestingError] = useState<string | null>(null);
  const [testingSteps, setTestingSteps] = useState<TestingStep[]>(initialTestingSteps);

  const panelHistory = useRef<PanelId[]>([null]);
  const panelCursor = useRef(0);
  const [, refreshHistory] = useState(0);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(HISTORY_KEY);
      if (stored) {
        const parsed = JSON.parse(stored) as ChatMessage[];
        setMessages(parsed.filter((item) => item.role === "user" || item.role === "assistant").slice(-80));
      }
    } catch {
      localStorage.removeItem(HISTORY_KEY);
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
    try {
      localStorage.setItem(HISTORY_KEY, JSON.stringify(messages.slice(-80)));
    } catch {
      // History persistence is best-effort only.
    }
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

  const setActivePanel = useCallback((panel: PanelId) => {
    setActivePanelState(panel);
    panelHistory.current = panelHistory.current.slice(0, panelCursor.current + 1);
    panelHistory.current.push(panel);
    panelCursor.current = panelHistory.current.length - 1;
    refreshHistory((value) => value + 1);
  }, []);

  const togglePanel = useCallback((panel: Exclude<PanelId, null>) => {
    setActivePanel(activePanel === panel ? null : panel);
  }, [activePanel, setActivePanel]);

  const toggleLog = useCallback(() => setLogVisible((value) => !value), []);

  const goBack = useCallback(() => {
    if (panelCursor.current <= 0) return;
    panelCursor.current -= 1;
    setActivePanelState(panelHistory.current[panelCursor.current]);
    refreshHistory((value) => value + 1);
  }, []);

  const goForward = useCallback(() => {
    if (panelCursor.current >= panelHistory.current.length - 1) return;
    panelCursor.current += 1;
    setActivePanelState(panelHistory.current[panelCursor.current]);
    refreshHistory((value) => value + 1);
  }, []);

  const sendMessage = useCallback(async (text: string, options?: { silentOpen?: boolean }) => {
    const query = text.trim();
    if (!query || isStreaming) return null;
    if (!options?.silentOpen) setActivePanel("chat");

    const userMessage: ChatMessage = { id: uid(), role: "user", content: query, timestamp: Date.now() };
    const assistantId = uid();
    setMessages((current) => [
      ...current,
      userMessage,
      { id: assistantId, role: "assistant", content: "", timestamp: Date.now() },
    ]);
    setIsStreaming(true);
    addLog({ level: "info", source: "chat", message: `Query submitted: ${query}` });

    let report: AgentReport | null = null;
    try {
      await streamResearchQuery(query, (event) => {
        if (event.type === "log") {
          const message = event.payload.msg ?? event.payload.message ?? "Backend event";
          addLog({ level: normalizeLevel(event.payload.kind ?? event.payload.level), source: normalizeSource(event.payload.channel ?? event.payload.source), message });
        }
        if (event.type === "step") {
          addLog({ level: "info", source: "execution", message: `Backend step ${event.payload.activeStep ?? ""} ${event.payload.label ?? ""}`.trim() });
        }
        if (event.type === "report") {
          report = event.payload;
          setReports((current) => [...current, event.payload].slice(-30));
          setMessages((current) => current.map((message) => (
            message.id === assistantId
              ? { ...message, content: event.payload.answer, report: event.payload }
              : message
          )));
        }
        if (event.type === "error") {
          throw new Error(event.payload.message);
        }
      });
      addLog({ level: "success", source: "chat", message: "Streaming response completed" });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Chat request failed";
      addLog({ level: "error", source: "chat", message });
      setMessages((current) => current.map((item) => (
        item.id === assistantId ? { ...item, content: `### Answer\n${message}` } : item
      )));
      throw error;
    } finally {
      setIsStreaming(false);
    }

    return report;
  }, [addLog, isStreaming, setActivePanel]);

  const regenerateLast = useCallback(async () => {
    const lastUser = [...messages].reverse().find((message) => message.role === "user");
    if (lastUser) await sendMessage(lastUser.content);
  }, [messages, sendMessage]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setReports([]);
    localStorage.removeItem(HISTORY_KEY);
    addLog({ level: "info", source: "chat", message: "Conversation history cleared" });
  }, [addLog]);

  const generatePortfolioArtifact = useCallback(async (oem: string) => {
    addLog({ level: "info", source: "portfolio", message: `Portfolio preview requested for ${oem}` });
    const preview = await generatePortfolioPreview(oem, fixedPortfolioColumns);
    const vehicleCount = preview.categories.reduce((sum, group) => sum + group.vehicles.length, 0);
    addLog({ level: "success", source: "portfolio", message: `Preview ready: ${preview.categories.length} groups, ${vehicleCount} vehicles` });
    const blob = await generatePortfolioDocx(oem, fixedPortfolioColumns);
    const filename = `${slug(oem)}_portfolio.docx`;
    setLatestArtifact({ blob, filename, source: "portfolio", createdAt: Date.now() });
    addLog({ level: "success", source: "portfolio", message: `DOCX ready: ${filename}` });
    return { preview, blob, filename };
  }, [addLog]);

  const markTestingStep = useCallback((index: number, status: TestingStep["status"]) => {
    setTestingSteps((current) => current.map((step, stepIndex) => (
      stepIndex === index ? { ...step, status } : step
    )));
  }, []);

  const runTestingWorkflow = useCallback(async () => {
    if (testingRunning) return;
    const startedAt = new Date().toISOString();
    setTestingRunning(true);
    setTestingComplete(false);
    setTestingError(null);
    setTestingSteps(initialTestingSteps());
    setLogVisible(true);
    addLog({ level: "info", source: "testing", message: "Automated testing workflow started" });

    try {
      markTestingStep(0, "running");
      setActivePanel("chat");
      await sendMessage("Compare Tata Motors CV and BharatBenz HCV lineups for last-mile and regional haulage.", { silentOpen: true });
      markTestingStep(0, "done");

      markTestingStep(1, "running");
      await delay(900);
      markTestingStep(1, "done");

      markTestingStep(2, "running");
      setActivePanel("portfolio");
      const portfolio = await generatePortfolioArtifact("Tata Motors Commercial Vehicles");
      markTestingStep(2, "done");

      markTestingStep(3, "running");
      await delay(900);
      markTestingStep(3, "done");

      markTestingStep(4, "running");
      setActivePanel("chat");
      await sendMessage("Given the generated portfolio, which OEM has the strongest EV readiness for last-mile deployment and why?", { silentOpen: true });
      markTestingStep(4, "done");

      markTestingStep(5, "running");
      const completedAt = new Date().toISOString();
      const conversation = [...messages];
      const collectedReports = [...reports];
      markTestingStep(5, "done");

      markTestingStep(6, "running");
      const blob = await generateTestingDocx({
        conversation,
        reports: collectedReports,
        metadata: {
          workflow: "automated-testing",
          portfolioOem: portfolio.preview.oem,
          portfolioFilename: portfolio.filename,
          reportCount: collectedReports.length,
          messageCount: conversation.length,
        },
        timestamps: { startedAt, completedAt },
      });
      const filename = `product_portfolio_agent_testing_${new Date().toISOString().slice(0, 10)}.docx`;
      setLatestArtifact({ blob, filename, source: "testing", createdAt: Date.now() });
      markTestingStep(6, "done");
      setTestingComplete(true);
      setActivePanel(null);
      addLog({ level: "success", source: "testing", message: `Combined testing DOCX ready: ${filename}` });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Testing workflow failed";
      setTestingError(message);
      setTestingSteps((current) => current.map((step) => step.status === "running" ? { ...step, status: "error" } : step));
      addLog({ level: "error", source: "testing", message });
      throw error;
    } finally {
      setTestingRunning(false);
    }
  }, [addLog, generatePortfolioArtifact, markTestingStep, messages, reports, sendMessage, setActivePanel, testingRunning]);

  const downloadLatest = useCallback(() => {
    if (!latestArtifact) return false;
    downloadBlob(latestArtifact.blob, latestArtifact.filename);
    addLog({ level: "success", source: "api", message: `Downloaded ${latestArtifact.filename}` });
    return true;
  }, [addLog, latestArtifact]);

  const value = useMemo<WorkspaceState>(() => ({
    activePanel,
    setActivePanel,
    togglePanel,
    logVisible,
    setLogVisible,
    toggleLog,
    canGoBack: panelCursor.current > 0,
    canGoForward: panelCursor.current < panelHistory.current.length - 1,
    goBack,
    goForward,
    messages,
    sendMessage,
    regenerateLast,
    clearChat,
    isStreaming,
    logs,
    addLog,
    reports,
    latestArtifact,
    setLatestArtifact,
    downloadLatest,
    testingRunning,
    testingSteps,
    testingError,
    testingComplete,
    runTestingWorkflow,
    generatePortfolioArtifact,
  }), [activePanel, addLog, clearChat, downloadLatest, generatePortfolioArtifact, goBack, goForward, isStreaming, latestArtifact, logVisible, logs, messages, regenerateLast, reports, runTestingWorkflow, sendMessage, setActivePanel, testingComplete, testingError, testingRunning, testingSteps, toggleLog, togglePanel]);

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
