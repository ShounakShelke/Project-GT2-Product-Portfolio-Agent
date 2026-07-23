import { useState } from "react";
import { ChevronDown, Check } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

export type ChatbotVersion = "Portfolio_V1" | "Portfolio_V2";

export type ModelSelectorProps = {
  chatbotVersion: ChatbotVersion;
  setChatbotVersion: (version: ChatbotVersion) => void;
  maxThinking: boolean;
  setMaxThinking: (enabled: boolean) => void;
  className?: string;
};

export function ModelSelector({
  chatbotVersion,
  setChatbotVersion,
  maxThinking,
  setMaxThinking,
  className,
}: ModelSelectorProps) {
  const [open, setOpen] = useState(false);

  const models: Array<{
    value: ChatbotVersion;
    label: string;
    description: string;
  }> = [
    {
      value: "Portfolio_V1",
      label: "Profolio_V1",
      description:
        "Quick responses for portfolio queries, comparisons, and basic research.",
    },
    {
      value: "Portfolio_V2",
      label: "Profolio_V2",
      description:
        "Deep reasoning, longer runtime, better citations, and comprehensive reports.",
    },
  ];

  const selectedModel = models.find((m) => m.value === chatbotVersion);

  return (
    <div className={cn("inline-flex items-center", className)}>
      <DropdownMenu open={open} onOpenChange={setOpen}>
        <DropdownMenuTrigger asChild>
          <Button
            variant="ghost"
            role="combobox"
            aria-expanded={open}
            className="rounded-full px-3 py-1.5 h-auto text-xs font-medium border border-border/50 bg-background/50 backdrop-blur shadow-sm hover:bg-accent/50"
          >
            <div className="flex items-center gap-1.5">
              <span className="font-semibold">{selectedModel?.label}</span>
              {maxThinking && (
                <span className="ml-1 text-[10px] uppercase tracking-wider text-tata-blue bg-tata-blue/10 px-1.5 py-0.5 rounded-full">
                  Max
                </span>
              )}
              <ChevronDown className="h-3 w-3 opacity-50 ml-0.5" />
            </div>
          </Button>
        </DropdownMenuTrigger>

        <DropdownMenuContent align="start" className="w-[320px] p-1.5">
          <div className="p-1">
            <h3 className="font-medium text-xs text-muted-foreground uppercase tracking-wider mb-2 px-2">Model</h3>
            <div className="space-y-1">
              {models.map((model) => (
                <DropdownMenuItem
                  key={model.value}
                  onSelect={() => setChatbotVersion(model.value)}
                  className={cn(
                    "flex flex-col items-start gap-1 p-2 rounded-md cursor-pointer",
                    "hover:bg-accent/50 transition-colors",
                    chatbotVersion === model.value && "bg-accent/30",
                  )}
                >
                  <div className="flex items-center w-full justify-between">
                    <span className="font-medium text-sm">{model.label}</span>
                    {chatbotVersion === model.value && (
                      <Check className="h-4 w-4 text-tata-blue" />
                    )}
                  </div>
                  <p className="text-xs text-muted-foreground leading-relaxed">
                    {model.description}
                  </p>
                </DropdownMenuItem>
              ))}
            </div>
          </div>

          <div className="border-t border-border mx-2 my-1" />

          <div className="p-2">
            <div className="flex items-center justify-between mb-1.5">
              <span className="text-sm font-medium">MaxThinking</span>
              <Switch
                checked={maxThinking}
                onCheckedChange={setMaxThinking}
                className="data-[state=checked]:bg-tata-blue"
              />
            </div>
            <p className="text-xs text-muted-foreground leading-relaxed">
              Extended reasoning for comprehensive analysis.
            </p>
          </div>
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  );
}
