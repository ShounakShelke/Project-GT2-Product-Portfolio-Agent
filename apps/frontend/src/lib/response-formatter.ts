import type { AgentReport } from "@/lib/product-portfolio-api";

// ── Helpers ──────────────────────────────────────────────────────────────────

function bulletList(items: string[]): string {
  return items
    .filter((s) => s.trim())
    .map((s) => `- ${s.trim()}`)
    .join("\n");
}

function numberedList(items: string[]): string {
  return items
    .filter((s) => s.trim())
    .map((s, i) => `${i + 1}. ${s.trim()}`)
    .join("\n");
}

function pickFindings(report: AgentReport, max = 6): string[] {
  const raw = (report.keyFindings || [])
    .flatMap((row) => Object.values(row || {}))
    .filter((v) => typeof v === "string" && String(v).trim().length > 10)
    .map(String);
  if (raw.length >= 2) return raw.slice(0, max);
  return report.answer
    .split(/\n+/)
    .map((l) => l.replace(/^[-*•\d.]\s*/, "").trim())
    .filter((l) => l.length > 15 && !l.startsWith("#"))
    .slice(0, max);
}

function pickSpecs(report: AgentReport, max = 5): string[] {
  return (report.specs || [])
    .slice(0, max)
    .map((spec) =>
      Object.entries(spec || {})
        .filter(([, v]) => String(v).trim())
        .map(([k, v]) => `**${k}:** ${v}`)
        .join(" · "),
    )
    .filter(Boolean);
}

function pickRecommendations(report: AgentReport, max = 4): string[] {
  const items: string[] = [];
  if (report.recommendation?.trim()) items.push(report.recommendation.trim());
  for (const d of report.decisionSummary || []) {
    if (d.recommendation?.trim()) items.push(d.recommendation.trim());
    if (d.rationale?.trim()) items.push(d.rationale.trim());
  }
  for (const adv of report.advantages || []) {
    for (const pt of (adv.points || []).slice(0, 2)) {
      if (pt?.trim()) items.push(`${adv.entity}: ${pt.trim()}`);
    }
  }
  if (items.length < 2) {
    const fallback = (report.executiveSummary || "")
      .split(/[.;]/)
      .map((p) => p.trim())
      .filter((p) => p.length > 20);
    items.push(...fallback);
  }
  
  const pointwise = items.flatMap(item => 
    item.split(/(?<=[.?!])\s+(?=[A-Z0-9])/)
  ).map(i => i.trim()).filter(i => i.length > 10);
  
  return [...new Set(pointwise)].slice(0, max * 2);
}

function trustBadge(score: number): string {
  const pct = Math.round(score);
  if (pct === 0) return "";
  const bar = pct >= 80 ? "🟢" : pct >= 60 ? "🟡" : "🔴";
  return `${bar} Trust score: **${pct}%**`;
}

// ── Main formatter ────────────────────────────────────────────────────────────

/**
 * Produce structured markdown for a given model / max_thinking combo.
 * - Portfolio_V1            → concise: summary + bullets
 * - Portfolio_V2            → detailed: exec summary + findings + specs + recs
 * - Portfolio_V1 + Max      → V1 + deeper reasoning chain
 * - Portfolio_V2 + Max      → V2 + full analysis (pros/cons, trust, blockers)
 */
export function formatConciseAnswer(
  report: AgentReport,
  modelVersion?: string,
  maxThinking?: boolean,
): string {
  const isV2 = modelVersion === "Portfolio_V2";
  const sections: string[] = [];

  // ── Always: main answer ───────────────────────────────────────────────────
  const answer = report.answer?.trim() || report.executiveSummary?.trim() || "Analysis complete.";
  sections.push(answer);

  // ── Key findings (all models) ─────────────────────────────────────────────
  const findings = pickFindings(report, isV2 ? 8 : 5);
  if (findings.length) {
    sections.push(`\n### Key Findings\n${bulletList(findings)}`);
  }

  // ── Specs (V2 or Max) ─────────────────────────────────────────────────────
  const specs = pickSpecs(report, isV2 ? 6 : 3);
  if (specs.length && (isV2 || maxThinking)) {
    sections.push(`\n### Technical Specifications\n${bulletList(specs)}`);
  }

  // ── Recommendations ───────────────────────────────────────────────────────
  const recs = pickRecommendations(report, isV2 ? 5 : 3);
  if (recs.length) {
    sections.push(`\n### Recommendations\n${numberedList(recs)}`);
  }

  // ── Max Thinking extras ───────────────────────────────────────────────────
  if (maxThinking) {
    // Advantages vs Disadvantages
    const pros = (report.advantages || []).flatMap((a) =>
      (a.points || []).slice(0, 3).map((p) => `**${a.entity}:** ${p}`),
    );
    const cons = (report.disadvantages || []).flatMap((d) =>
      (d.points || []).slice(0, 3).map((p) => `**${d.entity}:** ${p}`),
    );
    if (pros.length || cons.length) {
      let procon = "\n### Comparative Analysis";
      if (pros.length) procon += `\n\n**Advantages**\n${bulletList(pros)}`;
      if (cons.length) procon += `\n\n**Limitations**\n${bulletList(cons)}`;
      sections.push(procon);
    }

    // Decision summary / blockers
    const blockerLines: string[] = [];
    for (const d of report.decisionSummary || []) {
      if (d.blockers?.length) {
        blockerLines.push(
          ...d.blockers.map((b) => `**${d.entity}:** ${b}`),
        );
      }
    }
    if (blockerLines.length) {
      sections.push(`\n### Risk Factors\n${bulletList(blockerLines)}`);
    }

    // Trust score
    const trust = trustBadge(report.trustScore);
    if (trust) sections.push(`\n${trust}`);
  }

  // ── V2-only: executive summary footer ────────────────────────────────────
  if (isV2 && report.executiveSummary?.trim() && report.executiveSummary !== answer) {
    sections.push(`\n---\n> ${report.executiveSummary.trim()}`);
  }

  // ── Request Metrics ────────────────────────────────────────────────────────
  if (report.metrics) {
    const { llmTokens, searchTokens, graphTokens, retrievalTokens, latencyMs } = report.metrics;
    sections.push(`
<br/>
<details>
<summary><span style="font-size: 0.8em; color: gray;">Usage Metrics (${latencyMs}ms)</span></summary>

| Metric | Approx Tokens |
| --- | --- |
| **LLM Output** | ${llmTokens} |
| **Search/Web** | ${searchTokens} |
| **Graph DB** | ${graphTokens} |
| **Retrieval/Vector** | ${retrievalTokens} |
| **Latency** | ${latencyMs} ms |

</details>`);
  }

  return sections.join("\n").trim();
}
