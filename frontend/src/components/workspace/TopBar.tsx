import { ChevronLeft, ChevronRight, ClipboardList, Download, FlaskConical, LayoutDashboard, Lock, MessageCircle } from "lucide-react";
import { toast } from "sonner";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Progress } from "@/components/ui/progress";
import { useWorkspace } from "@/lib/workspace-context";
import { cn } from "@/lib/utils";

function IconButton({
  label,
  onClick,
  disabled,
  active,
  children,
}: {
  label: string;
  onClick?: () => void;
  disabled?: boolean;
  active?: boolean;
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
            "grid h-9 w-9 place-items-center rounded-full text-foreground/68 transition",
            "hover:bg-white/70 hover:text-foreground hover:shadow-sm",
            "disabled:cursor-not-allowed disabled:opacity-35 disabled:hover:bg-transparent",
            active && "bg-foreground text-background hover:bg-foreground hover:text-background",
          )}
          aria-label={label}
        >
          {children}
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
    const id = toast.loading("Running testing workflow", { description: "Starting comparison query" });
    try {
      await ws.runTestingWorkflow();
      toast.success("Testing DOCX ready", { id, description: "Use the Download icon to save it." });
    } catch (error) {
      toast.error("Testing failed", {
        id,
        description: error instanceof Error ? error.message.slice(0, 120) : "Backend request failed",
      });
    }
  };

  const download = () => {
    if (!ws.downloadLatest()) {
      toast.info("No DOCX available yet", {
        description: "Generate a portfolio or run the testing workflow first.",
      });
    }
  };

  return (
    <TooltipProvider delayDuration={150}>
      <div className="pointer-events-none fixed inset-x-0 top-3 z-50 flex flex-col items-center gap-2 px-3">
        <div
          className="glass-strong pointer-events-auto flex h-14 w-full max-w-[1180px] items-center gap-1 rounded-full px-3 shadow-[var(--shadow-float)]"
          role="toolbar"
          aria-label="Product Portfolio Agent navigation"
        >
          <div className="flex shrink-0 items-center gap-1">
            <IconButton label={ws.logVisible ? "Hide System Log" : "Show System Log"} active={ws.logVisible} onClick={ws.toggleLog}>
              <ClipboardList className="h-4 w-4" />
            </IconButton>
            <IconButton label="Back" disabled={!ws.canGoBack} onClick={ws.goBack}>
              <ChevronLeft className="h-4 w-4" />
            </IconButton>
            <IconButton label="Forward" disabled={!ws.canGoForward} onClick={ws.goForward}>
              <ChevronRight className="h-4 w-4" />
            </IconButton>
          </div>

          <div className="mx-2 flex min-w-0 flex-1 justify-center">
            <div className="glass flex h-9 min-w-[180px] max-w-[520px] flex-1 items-center justify-center gap-2 rounded-full px-4 text-sm font-semibold text-foreground/82">
              <Lock className="h-3.5 w-3.5 text-emerald-700" />
              <span className="truncate">ProductPortfolioAgent.TM.in</span>
            </div>
          </div>

          <div className="flex shrink-0 items-center gap-1">
            <IconButton label="Run Testing Workflow" disabled={ws.testingRunning} active={ws.testingRunning} onClick={runTesting}>
              <FlaskConical className={cn("h-4 w-4", ws.testingRunning && "animate-pulse")} />
            </IconButton>
            <IconButton label={ws.latestArtifact ? `Download ${ws.latestArtifact.filename}` : "Download latest DOCX"} onClick={download}>
              <Download className="h-4 w-4" />
            </IconButton>
            <IconButton label="Chatbot" active={ws.activePanel === "chat"} onClick={() => ws.togglePanel("chat")}>
              <MessageCircle className="h-4 w-4" />
            </IconButton>
            <IconButton label="Portfolio" active={ws.activePanel === "portfolio"} onClick={() => ws.togglePanel("portfolio")}>
              <LayoutDashboard className="h-4 w-4" />
            </IconButton>
          </div>
        </div>

        {(ws.testingRunning || ws.testingComplete || ws.testingError) && (
          <div className="glass-strong pointer-events-auto w-full max-w-[560px] rounded-2xl px-4 py-2 shadow-[var(--shadow-soft)]">
            <div className="flex items-center justify-between gap-3 text-xs">
              <span className="font-semibold">
                {ws.testingError ? "Testing needs attention" : ws.testingComplete ? "Testing complete" : "Testing workflow running"}
              </span>
              <span className="text-muted-foreground">{progress}%</span>
            </div>
            <Progress value={progress} className="mt-2 h-1.5" />
          </div>
        )}
      </div>
    </TooltipProvider>
  );
}
