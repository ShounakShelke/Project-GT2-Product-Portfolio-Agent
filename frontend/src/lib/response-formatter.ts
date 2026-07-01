import type { AgentReport } from "@/lib/product-portfolio-api";

function bullet(text: string) {
  const trimmed = text.trim();
  return trimmed ? `• ${trimmed}` : "";
}

function numbered(items: string[]) {
  return items
    .map((item, index) => (item.trim() ? `${index + 1}. ${item.trim()}` : ""))
    .filter(Boolean)
    .join("\n");
}

function extractBullets(report: AgentReport, max = 4): string[] {
  const fromFindings = report.keyFindings
    .flatMap((row) => Object.values(row))
    .filter((value) => typeof value === "string" && value.trim().length > 0)
    .map(String);

  if (fromFindings.length >= 2) return fromFindings.slice(0, max);

  const fromAnswer = report.answer
    .split(/\n+/)
    .map((line) => line.replace(/^[-*•]\s*/, "").trim())
    .filter((line) => line.length > 12 && !line.startsWith("#"));

  return (fromFindings.length ? fromFindings : fromAnswer).slice(0, max);
}

function extractRecommendations(report: AgentReport, max = 3): string[] {
  const items: string[] = [];

  if (report.recommendation.trim()) items.push(report.recommendation.trim());

  for (const row of report.decisionSummary) {
    if (row.recommendation.trim()) items.push(row.recommendation.trim());
    if (row.rationale.trim()) items.push(row.rationale.trim());
  }

  for (const adv of report.advantages) {
    for (const point of adv.points.slice(0, 1)) {
      if (point.trim()) items.push(`${adv.entity}: ${point.trim()}`);
    }
  }

  if (items.length >= 2) return [...new Set(items)].slice(0, max);

  const fallback = report.executiveSummary
    .split(/[.;]/)
    .map((part) => part.trim())
    .filter((part) => part.length > 20);

  return [...new Set([...items, ...fallback])].slice(0, max);
}

function extractFacts(report: AgentReport, max = 4): string[] {
  const facts: string[] = [];

  for (const spec of report.specs.slice(0, max)) {
    const parts = Object.entries(spec)
      .filter(([, value]) => String(value).trim())
      .slice(0, 3)
      .map(([key, value]) => `${key}: ${value}`);
    if (parts.length) facts.push(parts.join(" · "));
  }

  if (facts.length >= 2) return facts.slice(0, max);

  const summary = report.executiveSummary.trim();
  if (summary) facts.push(summary);

  if (report.trustScore > 0) {
    facts.push(`Trust score: ${Math.round(report.trustScore * 100)}%`);
  }

  return [...new Set(facts)].slice(0, max);
}

/** Transform verbose backend answers into concise, structured markdown. */
export function formatConciseAnswer(report: AgentReport): string {
  const summaryPoints = extractBullets(report);
  const recommendations = extractRecommendations(report);
  const facts = extractFacts(report);

  const sections = [
    "## Summary",
    summaryPoints.map(bullet).filter(Boolean).join("\n") || bullet(report.executiveSummary || report.answer.split("\n")[0] || "Analysis complete."),
    "",
    "## Recommendations",
    numbered(recommendations) || "1. Review the cited sources before procurement decisions.",
    "",
    "## Key Facts",
    facts.map((fact) => `- ${fact}`).join("\n") || "- See sources below for verified details.",
  ];

  return sections.join("\n").trim();
}
