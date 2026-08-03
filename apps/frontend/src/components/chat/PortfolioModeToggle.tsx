import React from "react";
// Assuming a generic button component exists or using standard HTML button for stub
// import { Button } from "@/components/ui/button";

export type PortfolioMode = "Portfolio-Flash" | "Portfolio-Max";

interface Props {
  mode: PortfolioMode;
  setMode: (mode: PortfolioMode) => void;
}

export function PortfolioModeToggle({ mode, setMode }: Props) {
  return (
    <button 
      onClick={() => setMode(mode === "Portfolio-Flash" ? "Portfolio-Max" : "Portfolio-Flash")}
      className="ml-2 text-xs h-7 px-2 border rounded-md bg-transparent hover:bg-muted/20 transition-colors"
    >
      {mode}
    </button>
  );
}
