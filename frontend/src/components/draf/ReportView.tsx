import { useState, type ReactNode } from "react";
import { ChevronDown, ExternalLink } from "lucide-react";
import { TrustAssessment, type TrustData } from "./TrustBadge";

export interface SourceRef {
  title: string;
  url: string;
  official: boolean;
  snippet?: string;
  accessedAt?: string;
  confidence?: number;
  type?: "Web" | "PDF" | "API";
  evidenceCount: number;
}

export interface OemCoverage {
  oem: string;
  requested: boolean;
  configured: boolean;
  evidenceStatus: string;
  productsEvaluated: string[];
  sourcesFound: number;
  procurementUse: string;
  notes?: string;
}

export interface RetrievalDiagnostics {
  structuredResultsFound: number;
  exactResultsFound: number;
  vectorResultsFound: number;
  graphResultsFound: number;
  sourceCount: number;
  productCount: number;
}

export interface AgentReport {
  query: string;
  answer: string;
  executiveSummary: string;
  keyFindings: { label: string; a: string; b?: string }[];
  specs: { label: string; a: string; b?: string }[];
  comparisonHeaders?: [string, string];
  advantages: { entity: string; points: string[] }[];
  disadvantages: { entity: string; points: string[] }[];
  recommendation: string;
  sources: SourceRef[];
  trust: TrustData;
  oemCoverage?: OemCoverage[];
  retrievalDiagnostics?: RetrievalDiagnostics;
}

function domainFor(url: string) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
}

function faviconFor(url: string) {
  const domain = domainFor(url);
  return `https://www.google.com/s2/favicons?domain=${encodeURIComponent(domain)}&sz=32`;
}

function sourceTypeLabel(source: SourceRef): string {
  const text = `${source.title} ${source.url}`.toLowerCase();
  if (source.official && source.type === "PDF" && /spec|technical|leaflet|note/.test(text)) {
    return "Official Specification Sheet";
  }
  if (source.official && source.type === "PDF") return "Official Brochure";
  if (source.official) return "Official Product Page";
  return source.type ?? "Web";
}

function inlineMarkdown(text: string): ReactNode[] {
  const nodes: ReactNode[] = [];
  const pattern = /(\[([^\]]+)\]\((https?:\/\/[^)]+)\)|`([^`]+)`|\*\*([^*]+)\*\*)/g;
  let cursor = 0;
  let match: RegExpExecArray | null;

  while ((match = pattern.exec(text))) {
    if (match.index > cursor) nodes.push(text.slice(cursor, match.index));
    if (match[2] && match[3]) {
      nodes.push(
        <a
          key={`${match.index}-link`}
          href={match[3]}
          target="_blank"
          rel="noreferrer"
          className="text-white underline decoration-white/30 underline-offset-4 hover:decoration-white"
        >
          {match[2]}
        </a>,
      );
    } else if (match[4]) {
      nodes.push(
        <code key={`${match.index}-code`} className="rounded bg-white/8 px-1.5 py-0.5 font-mono text-[0.9em] text-white">
          {match[4]}
        </code>,
      );
    } else if (match[5]) {
      nodes.push(
        <strong key={`${match.index}-strong`} className="font-semibold text-white">
          {match[5]}
        </strong>,
      );
    }
    cursor = pattern.lastIndex;
  }

  if (cursor < text.length) nodes.push(text.slice(cursor));
  return nodes;
}

function parseTable(lines: string[], start: number) {
  const rows: string[][] = [];
  let index = start;
  while (index < lines.length && lines[index].trim().startsWith("|")) {
    const cells = lines[index]
      .trim()
      .replace(/^\|/, "")
      .replace(/\|$/, "")
      .split("|")
      .map((cell) => cell.trim());
    rows.push(cells);
    index += 1;
  }
  return { rows, next: index };
}

function MarkdownAnswer({ answer }: { answer: string }) {
  const lines = answer.split("\n");
  const blocks: ReactNode[] = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i += 1;
      continue;
    }

    if (trimmed.startsWith("```")) {
      const code: string[] = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        code.push(lines[i]);
        i += 1;
      }
      i += 1;
      blocks.push(
        <pre key={`code-${i}`} className="overflow-x-auto rounded-[8px] bg-white/7 p-4 font-mono text-sm leading-6 text-white/88">
          <code>{code.join("\n")}</code>
        </pre>,
      );
      continue;
    }

    if (trimmed.startsWith("|")) {
      const { rows, next } = parseTable(lines, i);
      const header = rows[0] ?? [];
      const body = rows.slice(rows[1]?.every((cell) => /^:?-{3,}:?$/.test(cell)) ? 2 : 1);
      blocks.push(
        <div key={`table-${i}`} className="overflow-x-auto py-2">
          <table className="w-full min-w-[620px] border-collapse text-left text-sm">
            <thead>
              <tr className="border-b border-white/18">
                {header.map((cell, cellIndex) => (
                  <th key={cellIndex} className="px-3 py-3 font-semibold text-white">
                    {inlineMarkdown(cell)}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {body.map((row, rowIndex) => (
                <tr key={rowIndex} className="border-b border-white/8 align-top">
                  {row.map((cell, cellIndex) => (
                    <td key={cellIndex} className="px-3 py-3 text-white/78">
                      {inlineMarkdown(cell)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>,
      );
      i = next;
      continue;
    }

    if (/^#{1,3}\s/.test(trimmed)) {
      blocks.push(
        <h3 key={`h-${i}`} className="pt-3 text-xl font-semibold leading-8 text-white">
          {inlineMarkdown(trimmed.replace(/^#{1,3}\s/, ""))}
        </h3>,
      );
      i += 1;
      continue;
    }

    if (/^[-*]\s+/.test(trimmed)) {
      const items: string[] = [];
      while (i < lines.length && /^[-*]\s+/.test(lines[i].trim())) {
        items.push(lines[i].trim().replace(/^[-*]\s+/, ""));
        i += 1;
      }
      blocks.push(
        <ul key={`ul-${i}`} className="list-disc space-y-2 pl-6 text-[16px] leading-8 text-white/82">
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{inlineMarkdown(item)}</li>
          ))}
        </ul>,
      );
      continue;
    }

    blocks.push(
      <p key={`p-${i}`} className="text-[16.5px] leading-8 text-white/84">
        {inlineMarkdown(line)}
      </p>,
    );
    i += 1;
  }

  return <div className="space-y-5">{blocks}</div>;
}

function Sources({ sources }: { sources: SourceRef[] }) {
  if (!sources.length) return null;

  return (
    <section className="pt-4">
      <h3 className="mb-3 text-sm font-semibold text-white/70">Sources</h3>
      <div className="grid gap-2 sm:grid-cols-2">
        {sources.map((source, index) => (
          <a
            key={`${source.url}-${index}`}
            href={source.url}
            target="_blank"
            rel="noreferrer"
            className="group flex min-w-0 items-center gap-3 rounded-[8px] bg-white/[0.045] px-3 py-3 transition hover:bg-white/[0.075]"
          >
            <img
              src={faviconFor(source.url)}
              alt=""
              className="h-5 w-5 shrink-0 rounded-sm"
              loading="lazy"
            />
            <div className="min-w-0 flex-1">
              <div className="truncate text-sm font-semibold text-white/86 group-hover:text-white">
                {source.title}
              </div>
              <div className="mt-1 flex min-w-0 items-center gap-2 text-xs text-white/45">
                <span className="truncate">{domainFor(source.url)}</span>
                <span className="h-1 w-1 shrink-0 rounded-full bg-white/22" />
                <span className="truncate">{sourceTypeLabel(source)}</span>
              </div>
            </div>
            <ExternalLink className="h-4 w-4 shrink-0 text-white/38 transition group-hover:text-white/78" />
          </a>
        ))}
      </div>
    </section>
  );
}

export function ReportView({ report }: { report: AgentReport }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <article className="fade-up max-w-[800px] space-y-2">
      <section>
        <MarkdownAnswer answer={report.answer} />
      </section>

      <Sources sources={report.sources} />

      <section className="pt-4">
        <button
          type="button"
          onClick={() => setExpanded((value) => !value)}
          className="inline-flex items-center gap-2 rounded-full bg-white/[0.045] px-2 py-1 transition hover:bg-white/[0.075]"
          aria-expanded={expanded}
        >
          <TrustAssessment data={report.trust} compact />
          <ChevronDown
            className={`h-4 w-4 text-white/45 transition ${expanded ? "rotate-180" : ""}`}
          />
        </button>
        {expanded && (
          <div className="mt-3 max-w-md rounded-[8px] bg-white/[0.04] p-4">
            <TrustAssessment data={report.trust} />
          </div>
        )}
      </section>
    </article>
  );
}
