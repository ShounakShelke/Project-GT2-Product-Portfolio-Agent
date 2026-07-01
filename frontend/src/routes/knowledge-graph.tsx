import { createFileRoute } from "@tanstack/react-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Play,
  RefreshCw,
  Database,
  ChevronDown,
  AlertCircle,
  CheckCircle2,
  Loader2,
  Code2,
  X,
  Filter,
} from "lucide-react";
import { toast } from "sonner";

import {
  API_BASE,
  getGraphHealth,
  getGraphPresets,
  runCypherQuery,
  type GraphHealth,
} from "@/lib/product-portfolio-api";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/knowledge-graph")({
  head: () => ({
    meta: [{ title: "Knowledge Graph — Product Portfolio Agent" }],
  }),
  component: KnowledgeGraphPage,
});

type CypherRow = Record<string, unknown>;

const NODE_COLORS: Record<string, string> = {
  OEM: "#4F84C4",
  Product: "#FF9900",
  oem: "#4F84C4",
  product: "#FF9900",
  Brand: "#12C6B3",
  Category: "#12C6B3",
  default: "#4F84C4",
};

const FALLBACK_PRESETS = [
  {
    label: "Node count",
    query: "MATCH (n)\nRETURN count(n) AS count",
  },
  {
    label: "All OEMs",
    query: "MATCH (o:OEM)\nRETURN o.name AS name, o.country AS country\nLIMIT 30",
  },
  {
    label: "OEM → Products",
    query: "MATCH (o:OEM)-[:MAKES]->(p:Product)\nRETURN o.name AS oem, p.name AS product, p.category AS category\nORDER BY o.name\nLIMIT 40",
  },
];

function ForceGraphView({
  nodes,
  links,
}: {
  nodes: { id: string; name: string; label: string }[];
  links: { source: string; target: string; type: string }[];
}) {
  const [Fg, setFg] = useState<any>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [dims, setDims] = useState({ w: 800, h: 280 });

  useEffect(() => {
    import("react-force-graph-2d")
      .then((mod) => setFg(() => mod.default))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const obs = new ResizeObserver(() => {
      setDims({ w: el.clientWidth, h: el.clientHeight });
    });
    obs.observe(el);
    setDims({ w: el.clientWidth, h: el.clientHeight });
    return () => obs.disconnect();
  }, []);

  if (!Fg || nodes.length === 0) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
        Run a query to visualize graph relationships
      </div>
    );
  }

  return (
    <div ref={containerRef} className="h-full w-full bg-white">
      <Fg
        width={dims.w}
        height={dims.h}
        graphData={{ nodes, links }}
        backgroundColor="#FFFFFF"
        nodeLabel={(n: any) => `${n.name} [${n.label}]`}
        nodeColor={(n: any) => NODE_COLORS[n.label] ?? NODE_COLORS.default}
        nodeRelSize={7}
        linkColor={() => "#94A3B8"}
        linkWidth={1.5}
        linkDirectionalArrowLength={4}
        linkDirectionalArrowRelPos={1}
        linkLabel={(l: any) => l.type}
        onNodeClick={(node: any) => {
          toast.info(node.name, { description: `Label: ${node.label}` });
        }}
      />
    </div>
  );
}

function ResultTable({ rows }: { rows: CypherRow[] }) {
  if (rows.length === 0) {
    return <div className="py-8 text-center text-sm text-muted-foreground">Query returned 0 rows</div>;
  }

  const cols = Object.keys(rows[0]);
  return (
    <div className="overflow-auto">
      <table className="w-full min-w-max border-collapse text-left text-xs">
        <thead>
          <tr className="border-b border-border bg-muted/40">
            {cols.map((col) => (
              <th key={col} className="whitespace-nowrap px-4 py-2.5 font-semibold text-tata-blue">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, ri) => (
            <tr key={ri} className="border-b border-border align-top odd:bg-muted/20 hover:bg-tata-blue/5">
              {cols.map((col) => (
                <td key={col} className="px-4 py-2 text-foreground font-mono">
                  {row[col] === null || row[col] === undefined ? (
                    <span className="text-muted-foreground italic">null</span>
                  ) : typeof row[col] === "object" ? (
                    JSON.stringify(row[col])
                  ) : (
                    String(row[col])
                  )}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function buildGraphFromRows(data: CypherRow[]) {
  const nodesMap = new Map<string, { id: string; name: string; label: string }>();
  const links: { source: string; target: string; type: string }[] = [];

  data.forEach((row) => {
    Object.entries(row).forEach(([k, val]) => {
      if (typeof val === "string" && val.trim()) {
        const id = `${k}:${val}`;
        if (!nodesMap.has(id)) {
          nodesMap.set(id, { id, name: val, label: k });
        }
      }
    });
    if ("oem" in row && "product" in row) {
      links.push({
        source: `oem:${row.oem}`,
        target: `product:${row.product}`,
        type: "MAKES",
      });
    }
    if ("start" in row && "connected" in row) {
      links.push({
        source: `start:${row.start}`,
        target: `connected:${row.connected}`,
        type: String(row.rel ?? "RELATED"),
      });
    }
  });

  return { nodes: Array.from(nodesMap.values()), links };
}

function KnowledgeGraphPage() {
  const [health, setHealth] = useState<GraphHealth | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);
  const [presets, setPresets] = useState(FALLBACK_PRESETS);
  const [selectedPreset, setSelectedPreset] = useState(0);
  const [query, setQuery] = useState(FALLBACK_PRESETS[0].query);
  const [rows, setRows] = useState<CypherRow[]>([]);
  const [queryRunning, setQueryRunning] = useState(false);
  const [graphNodes, setGraphNodes] = useState<{ id: string; name: string; label: string }[]>([]);
  const [graphLinks, setGraphLinks] = useState<{ source: string; target: string; type: string }[]>([]);
  const [relFilter, setRelFilter] = useState<string>("all");
  const [selectedNode, setSelectedNode] = useState<{ id: string; name: string; label: string } | null>(null);

  const checkHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const data = await getGraphHealth();
      setHealth(data);
    } catch {
      setHealth({ connected: false, error: "Backend not reachable — ensure FastAPI is running" });
    } finally {
      setHealthLoading(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
    getGraphPresets()
      .then((items) => {
        if (items.length) {
          setPresets(items);
          setQuery(items[0].query);
        }
      })
      .catch(() => {});
  }, [checkHealth]);

  const runQuery = useCallback(async () => {
    if (!query.trim() || queryRunning) return;
    setQueryRunning(true);
    setRows([]);
    try {
      const data = await runCypherQuery(query.trim());
      setRows(data);
      const graph = buildGraphFromRows(data);
      setGraphNodes(graph.nodes);
      setGraphLinks(graph.links);
      toast.success(`${data.length} row${data.length !== 1 ? "s" : ""} returned`);
    } catch (e) {
      toast.error("Query failed", {
        description: e instanceof Error ? e.message : "Unknown error",
      });
    } finally {
      setQueryRunning(false);
    }
  }, [query, queryRunning]);

  const filteredLinks = useMemo(() => {
    if (relFilter === "all") return graphLinks;
    return graphLinks.filter((l) => l.type === relFilter);
  }, [graphLinks, relFilter]);

  const relationshipTypes = useMemo(
    () => [...new Set(graphLinks.map((l) => l.type))],
    [graphLinks],
  );

  const stats = useMemo(
    () => ({
      nodes: graphNodes.length,
      relationships: filteredLinks.length,
    }),
    [graphNodes.length, filteredLinks.length],
  );

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col bg-white">
      <div className="border-b border-border bg-white px-6 py-3">
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2">
            <Database className="h-4 w-4 text-tata-blue" />
            <h1 className="text-lg font-semibold text-foreground">Knowledge Graph</h1>
          </div>

          <div className="flex items-center gap-2">
            {healthLoading ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-muted-foreground" />
            ) : health?.connected ? (
              <div className="flex items-center gap-1.5 rounded-full bg-tata-ev/10 px-3 py-1 border border-tata-ev/30">
                <CheckCircle2 className="h-3 w-3 text-tata-ev" />
                <span className="text-[11px] font-semibold text-tata-ev">Neo4j Connected</span>
              </div>
            ) : (
              <div className="flex items-center gap-1.5 rounded-full bg-destructive/10 px-3 py-1 border border-destructive/30">
                <AlertCircle className="h-3 w-3 text-destructive" />
                <span className="text-[11px] font-semibold text-destructive">Neo4j Disconnected</span>
              </div>
            )}
            <Button variant="outline" size="sm" onClick={checkHealth} disabled={healthLoading} className="h-8 gap-1.5">
              <RefreshCw className={cn("h-3.5 w-3.5", healthLoading && "animate-spin")} />
              Refresh
            </Button>
          </div>

          <div className="ml-auto flex flex-wrap items-center gap-4 text-xs text-muted-foreground">
            <span>Database: {health?.database ?? "—"}</span>
            <span>Nodes: {health?.nodeCount ?? "—"}</span>
            <span>Relationships: {health?.relationshipCount ?? "—"}</span>
            <span className="font-mono">{API_BASE}</span>
          </div>
        </div>
      </div>

      <div className="flex min-h-0 flex-1 flex-col lg:flex-row">
        <aside className="w-full shrink-0 border-b border-border bg-card p-4 lg:w-56 lg:border-b-0 lg:border-r">
          <div className="text-xs uppercase tracking-wider text-muted-foreground mb-2">Preset queries</div>
          <div className="space-y-1.5 max-h-48 overflow-y-auto lg:max-h-none">
            {presets.map((p, i) => (
              <button
                key={p.label}
                type="button"
                onClick={() => {
                  setSelectedPreset(i);
                  setQuery(p.query);
                }}
                className={cn(
                  "w-full text-left rounded-md border px-3 py-2 text-xs transition",
                  selectedPreset === i
                    ? "border-tata-blue bg-tata-blue/5 text-foreground"
                    : "border-border hover:border-tata-blue-2",
                )}
              >
                {p.label}
              </button>
            ))}
          </div>
        </aside>

        <div className="flex min-h-0 flex-1 flex-col xl:flex-row">
          <div className="flex min-h-0 flex-1 flex-col border-b border-border xl:border-b-0 xl:border-r">
            <div className="flex items-center gap-2 border-b border-border px-4 py-2">
              <Code2 className="h-4 w-4 text-tata-blue" />
              <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Cypher editor</span>
            </div>
            <div className="flex min-h-0 flex-1 flex-col p-4 gap-3">
              <textarea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
                    e.preventDefault();
                    runQuery();
                  }
                }}
                spellCheck={false}
                className="min-h-[160px] flex-1 resize-none rounded-lg border border-border bg-white p-3 font-mono text-xs leading-relaxed text-foreground outline-none focus:border-tata-blue focus:ring-1 focus:ring-tata-blue/30"
              />
              <Button onClick={runQuery} disabled={queryRunning || !query.trim()} className="btn-brand gap-2">
                {queryRunning ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Running…
                  </>
                ) : (
                  <>
                    <Play className="h-4 w-4" /> Run Query (Ctrl+Enter)
                  </>
                )}
              </Button>
            </div>
          </div>

          <div className="flex min-h-0 w-full flex-col xl:w-[420px]">
            <div className="flex items-center justify-between border-b border-border px-4 py-2">
              <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Results {rows.length > 0 && `(${rows.length})`}
              </span>
              {relationshipTypes.length > 0 && (
                <div className="flex items-center gap-1.5">
                  <Filter className="h-3.5 w-3.5 text-muted-foreground" />
                  <select
                    value={relFilter}
                    onChange={(e) => setRelFilter(e.target.value)}
                    className="rounded-md border border-border bg-white px-2 py-1 text-xs"
                  >
                    <option value="all">All relationships</option>
                    {relationshipTypes.map((t) => (
                      <option key={t} value={t}>
                        {t}
                      </option>
                    ))}
                  </select>
                </div>
              )}
            </div>
            <div className="min-h-[200px] flex-1 overflow-auto p-2">
              {queryRunning ? (
                <div className="flex h-full items-center justify-center gap-2 text-sm text-muted-foreground">
                  <Loader2 className="h-4 w-4 animate-spin text-tata-blue" />
                  Executing Cypher…
                </div>
              ) : (
                <ResultTable rows={rows} />
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="border-t border-border bg-white">
        <div className="flex items-center justify-between border-b border-border px-4 py-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Graph visualization</span>
          <div className="flex gap-4 text-xs text-muted-foreground">
            <span>Visible nodes: {stats.nodes}</span>
            <span>Visible edges: {stats.relationships}</span>
          </div>
        </div>
        <div className="relative h-72">
          <ForceGraphView nodes={graphNodes} links={filteredLinks} />
          <div className="absolute bottom-3 left-3 rounded-lg border border-border bg-white/95 p-3 shadow-sm">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-2">Legend</div>
            {[["OEM", "#4F84C4"], ["Product", "#FF9900"], ["Category", "#12C6B3"]].map(([label, color]) => (
              <div key={label} className="flex items-center gap-2 text-[11px] text-foreground">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: color }} />
                {label}
              </div>
            ))}
          </div>
          {selectedNode && (
            <div className="absolute top-3 right-3 w-64 rounded-lg border border-border bg-white p-4 shadow-sm">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-xs text-muted-foreground">{selectedNode.label}</div>
                  <div className="text-sm font-semibold">{selectedNode.name}</div>
                </div>
                <button type="button" onClick={() => setSelectedNode(null)}>
                  <X className="h-4 w-4 text-muted-foreground" />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
