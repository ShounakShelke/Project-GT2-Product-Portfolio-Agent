import { Download, ExternalLink, FileJson, FileText } from "lucide-react";
import { Section } from "./Section";
import { TrustAssessment, type TrustData } from "./TrustBadge";

export interface SourceRef {
  title: string;
  url: string;
  official: boolean;
  snippet?: string;
  accessedAt?: string;
  confidence?: number;
  type?: "Web" | "PDF" | "API";
}

export interface AgentReport {
  query: string;
  executiveSummary: string;
  keyFindings: { label: string; a: string; b?: string }[];
  specs: { label: string; a: string; b?: string }[];
  comparisonHeaders?: [string, string];
  advantages: { entity: string; points: string[] }[];
  disadvantages: { entity: string; points: string[] }[];
  recommendation: string;
  sources: SourceRef[];
  trust: TrustData;
}

function download(filename: string, content: string, mime: string) {
  const blob = new Blob([content], { type: mime });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function toMarkdown(r: AgentReport): string {
  const lines: string[] = [];
  lines.push("# Project MAC Research Report", "", `**Query:** ${r.query}`, "");
  lines.push("## Executive Summary", "", r.executiveSummary, "");
  lines.push("## Key Findings", "");
  r.keyFindings.forEach((f) => lines.push(`- **${f.label}:** ${f.a}${f.b ? ` - ${f.b}` : ""}`));
  lines.push("", "## Specifications", "");
  const [ca, cb] = r.comparisonHeaders ?? ["Value", ""];
  lines.push(`| Spec | ${ca}${cb ? ` | ${cb}` : ""} |`);
  lines.push(`|---|---${cb ? "|---" : ""}|`);
  r.specs.forEach((s) => lines.push(`| ${s.label} | ${s.a}${cb ? ` | ${s.b ?? "-"}` : ""} |`));
  lines.push("", "## Recommendation", "", r.recommendation, "");
  lines.push("## Sources", "");
  r.sources.forEach((s, i) =>
    lines.push(
      `${i + 1}. [${s.title}](${s.url})${s.official ? " - _Official_" : ""}${s.accessedAt ? ` - accessed ${s.accessedAt}` : ""}`,
    ),
  );
  lines.push("", "---", `Trust score: ${r.trust.score}% - ${r.trust.crossVerification} cross-verification`);
  return lines.join("\n");
}

export function ReportView({ report }: { report: AgentReport }) {
  const [colA, colB] = report.comparisonHeaders ?? ["Value", ""];
  const showB = !!report.comparisonHeaders;

  return (
    <div className="fade-up space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-[22px] border border-white/10 bg-off-black px-4 py-3">
        <div className="text-xs font-semibold uppercase tracking-[0.18em] text-light-grey/58">
          Export Report
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() =>
              download(
                `mac26i-report-${Date.now()}.md`,
                toMarkdown(report),
                "text/markdown",
              )
            }
            className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-black px-3 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-light-grey transition hover:border-white/32 hover:text-white"
          >
            <FileText className="h-3 w-3" /> Markdown
          </button>
          <button
            onClick={() =>
              download(
                `mac26i-report-${Date.now()}.json`,
                JSON.stringify(report, null, 2),
                "application/json",
              )
            }
            className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-black px-3 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-light-grey transition hover:border-white/32 hover:text-white"
          >
            <FileJson className="h-3 w-3" /> JSON
          </button>
          <button
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 rounded-full border border-white/40 bg-white px-3 py-1.5 text-[11px] font-semibold uppercase tracking-wider text-black transition hover:bg-light-grey"
          >
            <Download className="h-3 w-3" /> PDF
          </button>
        </div>
      </div>

      <Section title="Executive Summary" index={1}>
        <p className="text-light-grey">{report.executiveSummary}</p>
      </Section>

      <Section title="Key Findings" index={2}>
        <ul className="space-y-2">
          {report.keyFindings.map((f, i) => (
            <li key={i} className="flex gap-3 rounded-[16px] border border-white/8 bg-black/24 p-3">
              <span className="min-w-[150px] text-xs font-semibold uppercase tracking-[0.14em] text-light-grey/58">
                {f.label}
              </span>
              <span className="text-light-grey">
                {f.a}
                {f.b && <span className="text-grey"> / </span>}
                {f.b}
              </span>
            </li>
          ))}
        </ul>
      </Section>

      <Section title="Technical Specifications" index={3}>
        <div className="overflow-x-auto">
          <table className="w-full border-separate border-spacing-0 text-xs">
            <thead>
              <tr>
                <th className="border-b border-white/10 px-3 py-2 text-left font-semibold uppercase tracking-[0.14em] text-light-grey/58">
                  Spec
                </th>
                <th className="border-b border-white/10 px-3 py-2 text-left font-semibold uppercase tracking-[0.14em] text-light-grey/58">
                  {colA}
                </th>
                {showB && (
                  <th className="border-b border-white/10 px-3 py-2 text-left font-semibold uppercase tracking-[0.14em] text-light-grey/58">
                    {colB}
                  </th>
                )}
              </tr>
            </thead>
            <tbody>
              {report.specs.map((s, i) => (
                <tr key={i}>
                  <td className="border-b border-white/8 px-3 py-2 text-light-grey/80">{s.label}</td>
                  <td className="border-b border-white/8 px-3 py-2 font-semibold text-white">{s.a}</td>
                  {showB && <td className="border-b border-white/8 px-3 py-2 font-semibold text-white">{s.b ?? "-"}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      {showB && (
        <Section title="Comparison Matrix" index={4}>
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {[colA, colB].map((name, idx) => (
              <div key={name} className="rounded-[18px] border border-white/10 bg-black/32 p-4">
                <div className="text-[10px] font-semibold uppercase tracking-[0.18em] text-light-grey/48">
                  Variant {String.fromCharCode(65 + idx)}
                </div>
                <div className="mt-1 text-sm font-semibold">{name}</div>
                <div className="mt-3 space-y-1.5 text-xs">
                  {report.specs.slice(0, 4).map((s) => (
                    <div key={s.label} className="flex justify-between gap-3">
                      <span className="text-light-grey/60">{s.label}</span>
                      <span className="text-right font-semibold text-white">{(idx === 0 ? s.a : s.b) ?? "-"}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </Section>
      )}

      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
        <Section title="Advantages" index={5}>
          <div className="space-y-3">
            {report.advantages.map((a) => (
              <div key={a.entity}>
                <div className="text-[10px] font-semibold uppercase tracking-[0.18em] text-trust-green">
                  {a.entity}
                </div>
                <ul className="mt-1 space-y-1 text-light-grey">
                  {a.points.map((p, i) => (
                    <li key={i} className="flex gap-2">
                      <span className="text-trust-green">+</span>
                      <span>{p}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </Section>

        <Section title="Disadvantages" index={6}>
          <div className="space-y-3">
            {report.disadvantages.map((a) => (
              <div key={a.entity}>
                <div className="text-[10px] font-semibold uppercase tracking-[0.18em] text-trust-orange">
                  {a.entity}
                </div>
                <ul className="mt-1 space-y-1 text-light-grey">
                  {a.points.map((p, i) => (
                    <li key={i} className="flex gap-2">
                      <span className="text-trust-orange">-</span>
                      <span>{p}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </Section>
      </div>

      <Section title="Final Recommendation" index={7}>
        <p className="text-light-grey">{report.recommendation}</p>
      </Section>

      <Section title="Sources & Traceability" index={8}>
        <ul className="space-y-3">
          {report.sources.map((s, i) => (
            <li key={i} className="rounded-[18px] border border-white/10 bg-black/32 p-3">
              <div className="flex items-start justify-between gap-3">
                <div className="flex min-w-0 flex-1 items-start gap-3">
                  <span className="mt-0.5 text-[10px] font-semibold text-light-grey/40">
                    [{String(i + 1).padStart(2, "0")}]
                  </span>
                  <div className="min-w-0 flex-1">
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noreferrer"
                      className="block truncate text-sm text-light-grey hover:text-white"
                    >
                      {s.title}
                    </a>
                    <div className="mt-1 flex flex-wrap items-center gap-1.5">
                      {s.official && (
                        <span className="rounded-full border border-trust-green/50 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-trust-green">
                          Official
                        </span>
                      )}
                      {s.type && (
                        <span className="rounded-full border border-white/10 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-light-grey/60">
                          {s.type}
                        </span>
                      )}
                      {typeof s.confidence === "number" && (
                        <span className="rounded-full border border-white/10 px-2 py-0.5 text-[9px] font-semibold uppercase tracking-wider text-light-grey/60">
                          Conf {s.confidence}%
                        </span>
                      )}
                      {s.accessedAt && (
                        <span className="text-[9px] font-semibold uppercase tracking-wider text-light-grey/40">
                          Accessed {s.accessedAt}
                        </span>
                      )}
                    </div>
                    {s.snippet && (
                      <blockquote className="mt-2 border-l-2 border-grey pl-2 text-[11px] italic text-light-grey/70">
                        "{s.snippet}"
                      </blockquote>
                    )}
                    <div className="mt-1 truncate text-[10px] text-light-grey/30">{s.url}</div>
                  </div>
                </div>
                <ExternalLink className="mt-1 h-3 w-3 shrink-0 text-light-grey/40" />
              </div>
            </li>
          ))}
        </ul>
      </Section>

      <TrustAssessment data={report.trust} />
    </div>
  );
}
