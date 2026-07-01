import { ChevronLeft, ChevronRight, PanelLeft, Home, Network, Info, Settings, FileBarChart2, Download, FlaskConical } from "lucide-react";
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
            "relative grid h-9 w-9 place-items-center rounded-full text-foreground/60 transition-all duration-200",
            "hover:bg-white/10 hover:text-foreground hover:scale-105",
            "disabled:opacity-40 disabled:hover:scale-100 disabled:hover:bg-transparent",
            active && "bg-primary/20 text-primary shadow-[0_0_12px_oklch(0.72_0.18_210/0.3)]",
            pulse && "bg-emerald-500/15 text-emerald-400",
          )}
          aria-label={label}
        >
          {children}
          {pulse && (
            <span className="absolute inset-0 -z-10 animate-ping rounded-full bg-emerald-400/30" />
          )}
        </button>
      </TooltipTrigger>
      <TooltipContent sideOffset={8} className="bg-card border-border/50 text-foreground text-xs">
        {label}
      </TooltipContent>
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
          {/* Left controls */}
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

          {/* Centre address bar */}
          <div className="mx-2 flex flex-1 justify-center">
            <div className="glass flex h-9 min-w-0 max-w-[520px] flex-1 items-center justify-center gap-2 rounded-full px-4 text-sm font-medium text-foreground/70">
              <span className="h-1.5 w-1.5 rounded-full bg-primary animate-pulse" />
              <span className="truncate text-xs tracking-wide">ProductPortfolioAgent · Commercial Vehicle Intelligence</span>
            </div>
          </div>

          {/* Right controls — NO Chat button */}
          <div className="flex items-center gap-1">
            <PillButton label="Home" onClick={() => ws.setActivePanel(null)}>
              <Home className="h-4 w-4" />
            </PillButton>
            <PillButton
              label="Report"
              active={ws.activePanel === "portfolio"}
              onClick={() => ws.togglePanel("portfolio")}
            >
              <FileBarChart2 className="h-4 w-4" />
            </PillButton>
            <PillButton
              label="Knowledge Graph"
              active={ws.activePanel === "graph"}
              onClick={() => ws.togglePanel("graph")}
            >
              <Network className="h-4 w-4" />
            </PillButton>
            <PillButton
              label="About"
              active={ws.activePanel === "about"}
              onClick={() => ws.togglePanel("about")}
            >
              <Info className="h-4 w-4" />
            </PillButton>
            <PillButton
              label={ws.testingComplete ? "Download Testing Report" : "Run Testing Workflow"}
              active={ws.testingRunning}
              pulse={ws.testingComplete}
              onClick={ws.testingComplete ? handleDownload : runTesting}
              disabled={ws.testingRunning}
            >
              {ws.testingComplete ? <Download className="h-4 w-4" /> : <FlaskConical className="h-4 w-4" />}
            </PillButton>
            <PillButton label="Settings" onClick={() => {}}>
              <Settings className="h-4 w-4" />
            </PillButton>
          </div>
        </div>

        {ws.testingComplete && (
          <div className="glass-strong pointer-events-auto animate-in fade-in slide-in-from-top-2 flex items-center gap-2 rounded-full px-4 py-1.5 text-xs font-medium text-emerald-400 shadow-[var(--shadow-soft)]">
            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-500" />
            Testing complete — click the download icon to save the report.
          </div>
        )}

        {ws.testingRunning && (
          <div className="glass-strong pointer-events-auto w-full max-w-[560px] rounded-2xl px-4 py-2 shadow-[var(--shadow-soft)]">
            <div className="flex items-center justify-between gap-3 text-xs">
              <span className="font-semibold text-foreground/80">Testing workflow running</span>
              <span className="text-muted-foreground">{progress}%</span>
            </div>
            <Progress value={progress} className="mt-2 h-1.5" />
          </div>
        )}
      </div>
    </TooltipProvider>
  );
}
