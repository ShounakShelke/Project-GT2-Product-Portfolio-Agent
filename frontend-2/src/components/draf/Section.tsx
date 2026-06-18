import { ChevronDown } from "lucide-react";
import { useState, type ReactNode } from "react";

export function Section({
  title,
  defaultOpen = true,
  children,
  index,
}: {
  title: string;
  defaultOpen?: boolean;
  children: ReactNode;
  index?: number;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="overflow-hidden rounded-[22px] border border-white/10 bg-off-black">
      <button
        onClick={() => setOpen(!open)}
        className="flex w-full items-center justify-between px-4 py-3 text-left transition-colors hover:bg-white/[0.05]"
      >
        <div className="flex items-center gap-3">
          {index !== undefined && (
            <span className="text-[10px] font-semibold text-light-grey/40">
              {String(index).padStart(2, "0")}
            </span>
          )}
          <span className="text-sm font-semibold uppercase tracking-[0.14em]">{title}</span>
        </div>
        <ChevronDown
          className={`h-4 w-4 text-light-grey/60 transition-transform ${
            open ? "rotate-180" : ""
          }`}
        />
      </button>
      {open && <div className="border-t border-white/10 px-4 py-4 text-sm leading-relaxed">{children}</div>}
    </div>
  );
}
