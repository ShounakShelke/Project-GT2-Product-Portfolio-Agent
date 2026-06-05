import { Check } from "lucide-react";

export const WORKFLOW_STEPS = [
  "Analyzing Query",
  "Planning Research Strategy",
  "Searching Official Sources",
  "Discovering Product Pages",
  "Reading Webpages",
  "Reading Brochures/PDFs",
  "Extracting Facts",
  "Cross-validating Evidence",
  "Generating Answer",
  "Calculating Trust Score",
  "Research Complete",
] as const;

export function WorkflowPanel({ activeIndex }: { activeIndex: number }) {
  return (
    <div className="flex h-full flex-col bg-black/35">
      <div className="border-b border-white/10 px-4 py-3">
        <div className="text-[10px] font-semibold uppercase tracking-[0.22em] text-light-grey/55">
          Agent Workflow
        </div>
        <div className="mt-1 text-sm font-semibold">Pipeline Status</div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto p-3">
        <ol className="space-y-2">
          {WORKFLOW_STEPS.map((s, i) => {
            const done = i < activeIndex;
            const active = i === activeIndex;
            return (
              <li
                key={s}
                className={`flex items-center gap-3 rounded-[18px] border px-3 py-2.5 transition-all ${
                  active
                    ? "border-white/32 bg-white/[0.08] pulse-glow"
                    : done
                    ? "border-white/12 bg-white/[0.04]"
                    : "border-white/8 bg-black/28"
                }`}
              >
                <div
                  className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full border text-[11px] font-semibold ${
                    done
                      ? "border-trust-green/60 bg-trust-green/10 text-trust-green"
                      : active
                      ? "border-white bg-white text-black"
                      : "border-white/18 text-white/36"
                  }`}
                >
                  {done ? <Check className="h-3 w-3" /> : i + 1}
                </div>
                <div className="min-w-0 flex-1">
                  <div
                    className={`truncate text-xs ${
                      active ? "text-white" : done ? "text-light-grey" : "text-white/36"
                    }`}
                  >
                    {s}
                  </div>
                </div>
                {active && (
                  <span className="rounded-full border border-trust-green/30 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-trust-green">
                    Running
                  </span>
                )}
                {done && (
                  <span className="text-[9px] font-semibold uppercase tracking-wider text-light-grey/42">
                    Done
                  </span>
                )}
              </li>
            );
          })}
        </ol>
      </div>
    </div>
  );
}
