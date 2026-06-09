import type { AgentReport } from "@/components/draf/ReportView";
import type { LogLine } from "@/components/draf/AgentTerminal";

export type DrafStreamEvent =
  | { type: "log"; payload: LogLine }
  | { type: "step"; payload: { activeStep: number } }
  | { type: "report"; payload: AgentReport }
  | { type: "error"; payload: { message: string } };

const API_BASE = import.meta.env.VITE_DRAF_API_URL ?? "http://127.0.0.1:8000";

export async function streamResearchQuery(
  query: string,
  onEvent: (event: DrafStreamEvent) => void,
): Promise<void> {
  const response = await fetch(`${API_BASE}/query/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });

  if (!response.ok || !response.body) {
    throw new Error(`Backend request failed with status ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";
    for (const line of lines) {
      if (!line.trim()) continue;
      onEvent(JSON.parse(line) as DrafStreamEvent);
    }
  }

  if (buffer.trim()) {
    onEvent(JSON.parse(buffer) as DrafStreamEvent);
  }
}

export async function generatePortfolioDocx(oem: string, columns: string[]): Promise<Blob> {
  const response = await fetch(`${API_BASE}/portfolio/docx`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ oem, columns }),
  });

  if (!response.ok) {
    throw new Error(`Portfolio document failed with status ${response.status}`);
  }

  return response.blob();
}
