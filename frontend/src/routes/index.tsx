import { createFileRoute } from "@tanstack/react-router";
import { Toaster } from "sonner";
import { WorkspaceProvider, useWorkspace } from "@/lib/workspace-context";
import { TopBar } from "@/components/workspace/TopBar";
import { SystemLogPanel } from "@/components/workspace/SystemLogPanel";
import { ChatPanel, FullPageChat } from "@/components/workspace/ChatPanel";
import { PortfolioPanel } from "@/components/workspace/PortfolioPanel";
import { Dashboard } from "@/components/workspace/Dashboard";
import { GraphPanel } from "@/components/workspace/GraphPanel";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Product Portfolio Agent" },
      {
        name: "description",
        content: "Commercial vehicle portfolio intelligence, observability, and DOCX generation.",
      },
      { property: "og:title", content: "Product Portfolio Agent" },
      {
        property: "og:description",
        content: "AI-powered commercial vehicle portfolio intelligence for OEM research workflows.",
      },
    ],
  }),
  component: Page,
});

function Page() {
  return (
    <WorkspaceProvider>
      <Workspace />
      <Toaster
        position="bottom-center"
        theme="dark"
        toastOptions={{
          className: "glass-strong rounded-2xl border border-white/10",
          style: { background: "oklch(0.13 0.008 240 / 0.90)", color: "oklch(0.93 0 0)" },
        }}
      />
    </WorkspaceProvider>
  );
}

function Workspace() {
  const ws = useWorkspace();
  return (
    <div className="min-h-screen">
      <TopBar />

      {/* Full-page chat is the home screen when no panel is active */}
      {ws.activePanel === null && <FullPageChat />}

      {/* Always-mounted panels */}
      <SystemLogPanel />

      {/* Floating chat widget — only visible when a panel is open */}
      {ws.activePanel !== null && <ChatPanel />}

      <PortfolioPanel />

      {/* Overlay panels */}
      <Dashboard />
      {ws.activePanel === "graph" && <GraphPanel />}
    </div>
  );
}
