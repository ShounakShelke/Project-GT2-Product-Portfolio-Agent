import { ChevronLeft, ChevronRight, PanelLeft, FlaskConical, Download, MessageCircle, LayoutDashboard, Lock } from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/lib/workspace-context";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

function PillButton({
  label,
  onClick,
  disabled,
  active,
  pulse,
  children,
}: {
  label: string;
  onClick?: () => void;
  disabled?: boolean;
  active?: boolean;
  pulse?: boolean;
  children: React.ReactNode;
}) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <button
          type="button"
          onClick={onClick}
          disabled={disabled}
          className={cn(
            "relative grid h-9 w-9 place-items-center rounded-full text-foreground/70 transition-all",
            "hover:bg-white/60 hover:text-foreground hover:scale-105",
            "disabled:opacity-40 disabled:hover:scale-100 disabled:hover:bg-transparent",
            active && "bg-primary/15 text-primary",
            pulse && "bg-emerald-500/15 text-emerald-700",
          )}
          aria-label={label}
        >
          {children}
          {pulse && (
            <span className="absolute inset-0 -z-10 animate-ping rounded-full bg-emerald-400/40" />
          )}
        </button>
      </TooltipTrigger>
      <TooltipContent sideOffset={8}>{label}</TooltipContent>
    </Tooltip>
  );
}

export function TopBar() {
  const ws = useWorkspace();
  const done = ws.testingSteps.filter((step) => step.status === "done").length;
  const progress = ws.testingSteps.length ? Math.round((done / ws.testingSteps.length) * 100) : 0;

  const runTesting = async () => {
    const id = toast.loading("Running testing workflow…", { description: "Sending comparison query…" });
    try {
      await ws.runTestingWorkflow();
      toast.success("Testing complete", { id, description: "Download the report from the top bar." });
    } catch (error) {
      toast.error("Testing failed", {
        id,
        description: error instanceof Error ? error.message.slice(0, 120) : "Backend request failed",
      });
    }
  };

  const handleDownload = () => {
    if (!ws.testingComplete) {
      toast.error("Run the Testing workflow first", {
        description: "The top-bar Download button releases the consolidated testing report.",
      });
      return;
    }
    if (!ws.downloadTestingReport()) {
      toast.info("No report available yet", {
        description: "Run Testing or generate a Portfolio first.",
      });
    }
  };

  return (
    <TooltipProvider delayDuration={200}>
      <div className="pointer-events-none fixed inset-x-0 top-3 z-50 flex flex-col items-center gap-2 px-4">
        <div
          className="glass-strong pointer-events-auto flex h-14 w-[92%] max-w-[1400px] items-center gap-1 rounded-[22px] px-3 shadow-[var(--shadow-float)]"
          role="toolbar"
          aria-label="Workspace top bar"
        >
          <div className="flex items-center gap-1">
            <PillButton
              label={ws.logVisible ? "Hide System Log" : "Show System Log"}
              active={ws.logVisible}
              onClick={ws.toggleLog}
            >
              <PanelLeft className="h-4 w-4" />
            </PillButton>
            <PillButton label="Back" disabled={!ws.canGoBack} onClick={ws.goBack}>
              <ChevronLeft className="h-4 w-4" />
            </PillButton>
            <PillButton label="Forward" disabled={!ws.canGoForward} onClick={ws.goForward}>
              <ChevronRight className="h-4 w-4" />
            </PillButton>
          </div>

          <div className="mx-2 flex flex-1 justify-center">
            <div className="glass flex h-9 min-w-0 max-w-[520px] flex-1 items-center justify-center gap-2 rounded-full px-4 text-sm font-medium text-foreground/80">
              <Lock className="h-3.5 w-3.5 text-primary" />
              <span className="truncate">ProductPortfolioAgent.TM.in</span>
            </div>
          </div>

          <div className="flex items-center gap-1">
            <PillButton label="Run Testing Workflow" disabled={ws.testingRunning} onClick={runTesting}>
              <FlaskConical className={cn("h-4 w-4", ws.testingRunning && "animate-pulse")} />
            </PillButton>
            <PillButton
              label={ws.testingComplete ? "Download Testing Report" : "Download (run Testing first)"}
              pulse={ws.testingComplete}
              onClick={handleDownload}
            >
              <Download className="h-4 w-4" />
            </PillButton>
            <PillButton label="Chatbot" active={ws.activePanel === "chat"} onClick={() => ws.togglePanel("chat")}>
              <MessageCircle className="h-4 w-4" />
            </PillButton>
            <PillButton label="Portfolio" active={ws.activePanel === "portfolio"} onClick={() => ws.togglePanel("portfolio")}>
              <LayoutDashboard className="h-4 w-4" />
            </PillButton>
          </div>
        </div>

        {ws.testingComplete && (
          <div className="glass-strong pointer-events-auto animate-in fade-in slide-in-from-top-2 flex items-center gap-2 rounded-full px-4 py-1.5 text-xs font-medium text-emerald-800 shadow-[var(--shadow-soft)]">
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-500" />
            Cloud chat · Testing is completed — you can download the report here.
          </div>
        )}

        {ws.testingRunning && (
          <div className="glass-strong pointer-events-auto w-full max-w-[560px] rounded-2xl px-4 py-2 shadow-[var(--shadow-soft)]">
            <div className="flex items-center justify-between gap-3 text-xs">
              <span className="font-semibold">Testing workflow running</span>
              <span className="text-muted-foreground">{progress}%</span>
            </div>
            <Progress value={progress} className="mt-2 h-1.5" />
          </div>
        )}
      </div>
    </TooltipProvider>
  );
}
