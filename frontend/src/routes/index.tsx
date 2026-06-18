import { createFileRoute } from "@tanstack/react-router";
import { Toaster } from "sonner";
import { WorkspaceProvider } from "@/lib/workspace-context";
import { TopBar } from "@/components/workspace/TopBar";
import { SystemLogPanel } from "@/components/workspace/SystemLogPanel";
import { ChatPanel } from "@/components/workspace/ChatPanel";
import { PortfolioPanel } from "@/components/workspace/PortfolioPanel";
import { Dashboard } from "@/components/workspace/Dashboard";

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
        toastOptions={{
          className: "glass-strong rounded-2xl",
        }}
      />
    </WorkspaceProvider>
  );
}

function Workspace() {
  return (
    <div className="min-h-screen">
      <TopBar />
      <Dashboard />
      <SystemLogPanel />
      <ChatPanel />
      <PortfolioPanel />
    </div>
  );
}
