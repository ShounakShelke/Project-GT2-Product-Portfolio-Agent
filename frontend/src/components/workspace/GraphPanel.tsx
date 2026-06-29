import { useEffect, useState, useRef, useCallback } from "react";
import { X, Play, RefreshCw, Database, ChevronDown, AlertCircle, CheckCircle2, Loader2, Code2 } from "lucide-react";
import { useWorkspace } from "@/lib/workspace-context";
import { toast } from "sonner";
import { cn } from "@/lib/utils";

/* ─── Cypher preset queries ──────────────────────────── */
const CYPHER_PRESETS = [
  {
    label: "Node count by label",
    query: "MATCH (n)\nRETURN labels(n)[0] AS label, count(n) AS count\nORDER BY count DESC",
  },
  {
    label: "All OEMs",
    query: "MATCH (o:OEM)\nRETURN o.name AS name, o.country AS country\nLIMIT 30",
  },
  {
    label: "OEM → Products",
    query: "MATCH (o:OEM)-[:MAKES]->(p:Product)\nRETURN o.name AS oem, p.name AS product, p.category AS category\nORDER BY o.name\nLIMIT 40",
  },
  {
    label: "Products by category",
    query: "MATCH (p:Product)\nRETURN p.category AS category, count(p) AS count\nORDER BY count DESC",
  },
  {
    label: "Product details",
    query: "MATCH (p:Product)\nRETURN p.name AS name, p.manufacturer AS manufacturer,\n       p.category AS category, p.powertrain AS powertrain\nLIMIT 25",
  },
  {
    label: "Relationship types",
    query: "MATCH ()-[r]->()\nRETURN type(r) AS relationship, count(r) AS count\nORDER BY count DESC",
  },
  {
    label: "Graph neighbourhood (Tata)",
    query: "MATCH path = (n)-[*1..2]-(m)\nWHERE n.name CONTAINS 'Tata'\nRETURN n.name AS start, type(relationships(path)[0]) AS rel,\n       m.name AS connected\nLIMIT 30",
  },
  {
    label: "All nodes & labels",
    query: "MATCH (n)\nRETURN id(n) AS id, labels(n) AS labels, n.name AS name\nLIMIT 50",
  },
];

type CypherRow = Record<string, unknown>;

type GraphHealth = {
  connected: boolean;
  nodeCount?: number;
  relationshipCount?: number;
  database?: string;
  error?: string;
};

/* ─── Force-graph lazy-loaded ────────────────────────── */
function ForceGraphView({ nodes, links }: { nodes: { id: string; name: string; label: string }[]; links: { source: string; target: string; type: string }[] }) {
  const [Fg, setFg] = useState<any>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [dims, setDims] = useState({ w: 600, h: 300 });

  useEffect(() => {
    import("react-force-graph-2d").then((mod) => setFg(() => mod.default)).catch(() => {});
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

  const NODE_COLORS: Record<string, string> = {
    OEM: "#38bdf8",
    Product: "#4ade80",
    Brand: "#f472b6",
    Technology: "#c084fc",
    Category: "#fb923c",
  };

  if (!Fg || nodes.length === 0) return null;

  return (
    <div ref={containerRef} className="h-full w-full">
      <Fg
        width={dims.w}
        height={dims.h}
        graphData={{ nodes, links }}
        backgroundColor="transparent"
        nodeLabel={(n: any) => `${n.name} [${n.label}]`}
        nodeColor={(n: any) => NODE_COLORS[n.label] ?? "#64748b"}
        nodeRelSize={6}
        linkColor={() => "rgba(255,255,255,0.20)"}
        linkDirectionalArrowLength={4}
        linkDirectionalArrowRelPos={1}
        linkLabel={(l: any) => l.type}
        nodeCanvasObjectMode={() => "after"}
        nodeCanvasObject={(node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
          if (globalScale < 1.2) return;
          const label = node.name?.slice(0, 18) ?? "";
          ctx.font = `${10 / globalScale}px Inter, sans-serif`;
          ctx.fillStyle = "rgba(255,255,255,0.7)";
          ctx.textAlign = "center";
          ctx.fillText(label, node.x, node.y + 10);
        }}
      />
    </div>
  );
}

/* ─── Result table ───────────────────────────────────── */
function ResultTable({ rows }: { rows: CypherRow[] }) {
  if (rows.length === 0) return (
    <div className="py-8 text-center text-sm text-muted-foreground">Query returned 0 rows</div>
  );

  const cols = Object.keys(rows[0]);
  return (
    <div className="overflow-auto">
      <table className="w-full min-w-max border-collapse text-left text-xs">
        <thead>
          <tr className="border-b border-white/15">
            {cols.map((col) => (
              <th key={col} className="whitespace-nowrap px-4 py-2.5 font-semibold text-primary">{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, ri) => (
            <tr key={ri} className="border-b border-white/8 align-top odd:bg-white/[0.03] hover:bg-white/[0.06] transition-colors">
              {cols.map((col) => (
                <td key={col} className="px-4 py-2 text-foreground/75 font-mono">
                  {row[col] === null || row[col] === undefined ? (
                    <span className="text-muted-foreground/50 italic">null</span>
                  ) : typeof row[col] === "object" ? (
                    <span className="text-primary/70">{JSON.stringify(row[col])}</span>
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

export function GraphPanel() {
  const ws = useWorkspace();

  const [health, setHealth] = useState<GraphHealth | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);

  const [selectedPreset, setSelectedPreset] = useState(0);
  const [query, setQuery] = useState(CYPHER_PRESETS[0].query);
  const [rows, setRows] = useState<CypherRow[]>([]);
  const [queryRunning, setQueryRunning] = useState(false);
  const [graphNodes, setGraphNodes] = useState<{ id: string; name: string; label: string }[]>([]);
  const [graphLinks, setGraphLinks] = useState<{ source: string; target: string; type: string }[]>([]);
  const [showGraph, setShowGraph] = useState(true);
  const [activeTab, setActiveTab] = useState<"table" | "graph">("table");

  /* Check health when panel opens */
  const checkHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const res = await fetch("http://localhost:8000/graph/health");
      if (!res.ok) throw new Error("Health check failed");
      const data = await res.json();
      setHealth({ connected: data.connected ?? false, nodeCount: data.nodeCount, relationshipCount: data.relationshipCount, database: data.database, error: data.error });
    } catch {
      setHealth({ connected: false, error: "Backend not reachable — make sure the FastAPI server is running" });
    } finally {
      setHealthLoading(false);
    }
  }, []);

  useEffect(() => {
    if (ws.activePanel === "graph") checkHealth();
  }, [ws.activePanel, checkHealth]);

  /* Run a Cypher query */
  const runQuery = useCallback(async () => {
    if (!query.trim() || queryRunning) return;
    setQueryRunning(true);
    setRows([]);
    try {
      const res = await fetch("http://localhost:8000/graph/cypher", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: query.trim(), params: {} }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail ?? "Query failed");
      }
      const data: CypherRow[] = await res.json();
      setRows(data);

      /* Build graph data from rows that have name/id fields */
      const nodesMap = new Map<string, { id: string; name: string; label: string }>();
      const links: { source: string; target: string; type: string }[] = [];

      data.forEach((row) => {
        const keys = Object.keys(row);
        keys.forEach((k) => {
          const val = row[k];
          if (typeof val === "string") {
            const id = `${k}:${val}`;
            if (!nodesMap.has(id)) {
              nodesMap.set(id, { id, name: val, label: k.charAt(0).toUpperCase() + k.slice(1) });
            }
          }
        });
        if ("oem" in row && "product" in row) {
          links.push({ source: `oem:${row.oem}`, target: `product:${row.product}`, type: "MAKES" });
        }
      });

      setGraphNodes(Array.from(nodesMap.values()));
      setGraphLinks(links);
      toast.success(`${data.length} row${data.length !== 1 ? "s" : ""} returned`);
    } catch (e) {
      toast.error("Query failed", { description: e instanceof Error ? e.message : "Unknown error" });
    } finally {
      setQueryRunning(false);
    }
  }, [query, queryRunning]);

  if (ws.activePanel !== "graph") return null;

  return (
    <div className="fixed inset-0 z-50 flex flex-col animate-in fade-in duration-200" style={{ background: "oklch(0 0 0 / 0.75)", backdropFilter: "blur(12px)" }}>
      <div className="flex h-full flex-col mx-auto w-full max-w-[1400px] p-4 gap-3">

        {/* ── Header ──────────────────────────────────────── */}
        <div className="glass-strong flex items-center gap-4 rounded-[18px] px-5 py-3 border border-white/10">
          <div className="flex items-center gap-2.5">
            <div className="grid h-9 w-9 place-items-center rounded-full bg-primary/20 text-primary">
              <Database className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-foreground">Live Knowledge Graph</h2>
              <p className="text-[11px] text-muted-foreground">Neo4j · Cypher Query Console</p>
            </div>
          </div>

          {/* Health badge */}
          <div className="flex items-center gap-2">
            {healthLoading ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-muted-foreground" />
            ) : health?.connected ? (
              <div className="flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-3 py-1 border border-emerald-500/25">
                <CheckCircle2 className="h-3 w-3 text-emerald-400" />
                <span className="text-[11px] font-semibold text-emerald-400">Connected</span>
                {health.nodeCount !== undefined && (
                  <span className="text-[10px] text-emerald-400/70">· {health.nodeCount} nodes · {health.relationshipCount} rels</span>
                )}
              </div>
            ) : health ? (
              <div className="flex items-center gap-1.5 rounded-full bg-rose-500/15 px-3 py-1 border border-rose-500/25">
                <AlertCircle className="h-3 w-3 text-rose-400" />
                <span className="text-[11px] font-semibold text-rose-400">Disconnected</span>
              </div>
            ) : null}
            <button
              type="button"
              onClick={checkHealth}
              disabled={healthLoading}
              className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/10 text-muted-foreground hover:text-foreground transition"
              title="Refresh health"
            >
              <RefreshCw className={cn("h-3.5 w-3.5", healthLoading && "animate-spin")} />
            </button>
          </div>

          <div className="ml-auto">
            <button
              type="button"
              onClick={() => ws.setActivePanel(null)}
              className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/10 text-muted-foreground hover:text-foreground transition"
              aria-label="Close"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {/* ── Disconnected error ───────────────────────────── */}
        {health && !health.connected && (
          <div className="glass-strong rounded-[18px] border border-rose-500/25 p-5">
            <div className="flex items-start gap-3">
              <AlertCircle className="h-5 w-5 shrink-0 text-rose-400 mt-0.5" />
              <div className="space-y-1">
                <p className="text-sm font-semibold text-rose-400">Neo4j not connected</p>
                <p className="text-xs text-muted-foreground">{health.error}</p>
                <div className="mt-3 rounded-xl bg-black/40 border border-white/10 p-3 font-mono text-xs text-emerald-300 space-y-1">
                  <p className="text-muted-foreground"># Fix: install neo4j driver in backend</p>
                  <p>uv pip install "neo4j&gt;=5.25.0"</p>
                  <p className="text-muted-foreground mt-2"># Connection URI</p>
                  <p>NEO4J_URI=neo4j://127.0.0.1:7687</p>
                  <p>NEO4J_DATABASE=productdetails</p>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── Main content area ─────────────────────────────── */}
        <div className="flex min-h-0 flex-1 gap-3">

          {/* Left: Query editor */}
          <div className="glass-strong flex w-[380px] shrink-0 flex-col rounded-[18px] border border-white/10 overflow-hidden">
            {/* Preset selector */}
            <div className="border-b border-white/10 p-3">
              <label className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">Preset Queries</label>
              <div className="relative mt-1.5">
                <select
                  value={selectedPreset}
                  onChange={(e) => {
                    const idx = Number(e.target.value);
                    setSelectedPreset(idx);
                    setQuery(CYPHER_PRESETS[idx].query);
                  }}
                  className="w-full appearance-none rounded-xl border border-white/15 bg-white/5 py-2 pl-3 pr-8 text-xs text-foreground outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/30"
                >
                  {CYPHER_PRESETS.map((p, i) => (
                    <option key={i} value={i} className="bg-[#0d1117]">{p.label}</option>
                  ))}
                </select>
                <ChevronDown className="pointer-events-none absolute right-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
              </div>
            </div>

            {/* Cypher editor */}
            <div className="flex flex-1 flex-col p-3 gap-2">
              <div className="flex items-center gap-2">
                <Code2 className="h-3.5 w-3.5 text-primary" />
                <span className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">Cypher Query</span>
              </div>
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
                className="flex-1 resize-none rounded-xl border border-white/15 bg-black/40 p-3 font-mono text-xs leading-relaxed text-emerald-300 outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/30 placeholder:text-muted-foreground/40"
                placeholder="MATCH (n) RETURN n LIMIT 10"
                style={{ minHeight: "200px" }}
              />
              <button
                type="button"
                onClick={runQuery}
                disabled={queryRunning || !query.trim()}
                className="flex w-full items-center justify-center gap-2 rounded-full bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground shadow-[0_0_12px_oklch(0.72_0.18_210/0.3)] transition hover:opacity-90 disabled:opacity-40"
              >
                {queryRunning ? (
                  <><Loader2 className="h-4 w-4 animate-spin" /> Running…</>
                ) : (
                  <><Play className="h-4 w-4" /> Run Query <span className="text-[10px] opacity-70">(Ctrl+Enter)</span></>
                )}
              </button>
            </div>

            {/* Connection info */}
            <div className="border-t border-white/10 px-3 py-2.5 space-y-1">
              <div className="text-[10px] text-muted-foreground/60 font-mono">neo4j://127.0.0.1:7687</div>
              <div className="text-[10px] text-muted-foreground/60 font-mono">db: productdetails · APOC + GDS + GenAI</div>
            </div>
          </div>

          {/* Right: Results */}
          <div className="glass-strong flex flex-1 flex-col rounded-[18px] border border-white/10 overflow-hidden min-w-0">
            {/* Tab bar */}
            <div className="flex items-center gap-1 border-b border-white/10 px-4 pt-3 pb-0">
              <button
                type="button"
                onClick={() => setActiveTab("table")}
                className={cn(
                  "rounded-t-lg px-4 py-2 text-xs font-semibold transition border-b-2",
                  activeTab === "table"
                    ? "border-primary text-primary"
                    : "border-transparent text-muted-foreground hover:text-foreground",
                )}
              >
                Table Results {rows.length > 0 && <span className="ml-1 rounded-full bg-primary/20 px-1.5 py-0.5 text-[10px] text-primary">{rows.length}</span>}
              </button>
              <button
                type="button"
                onClick={() => setActiveTab("graph")}
                className={cn(
                  "rounded-t-lg px-4 py-2 text-xs font-semibold transition border-b-2",
                  activeTab === "graph"
                    ? "border-primary text-primary"
                    : "border-transparent text-muted-foreground hover:text-foreground",
                )}
              >
                Graph View {graphNodes.length > 0 && <span className="ml-1 rounded-full bg-primary/20 px-1.5 py-0.5 text-[10px] text-primary">{graphNodes.length}</span>}
              </button>
            </div>

            {/* Table view */}
            {activeTab === "table" && (
              <div className="flex-1 overflow-auto">
                {rows.length === 0 && !queryRunning ? (
                  <div className="flex h-full flex-col items-center justify-center gap-3 text-center p-8">
                    <div className="grid h-14 w-14 place-items-center rounded-2xl bg-primary/10 text-primary">
                      <Database className="h-6 w-6" />
                    </div>
                    <p className="text-sm font-semibold text-foreground/60">Select a preset or write a Cypher query and click Run</p>
                    <p className="text-xs text-muted-foreground max-w-sm">
                      Queries run against your local Neo4j instance at <code className="text-primary font-mono">neo4j://127.0.0.1:7687</code>
                    </p>
                    <div className="mt-2 grid grid-cols-2 gap-2 w-full max-w-sm">
                      {CYPHER_PRESETS.slice(0, 4).map((p, i) => (
                        <button
                          key={i}
                          type="button"
                          onClick={() => { setSelectedPreset(i); setQuery(p.query); }}
                          className="rounded-xl border border-white/10 bg-white/5 p-2.5 text-left text-[11px] text-foreground/70 hover:bg-white/10 hover:text-foreground transition"
                        >
                          {p.label}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : queryRunning ? (
                  <div className="flex h-full items-center justify-center gap-3 text-muted-foreground">
                    <Loader2 className="h-5 w-5 animate-spin text-primary" />
                    <span className="text-sm">Executing Cypher query…</span>
                  </div>
                ) : (
                  <ResultTable rows={rows} />
                )}
              </div>
            )}

            {/* Graph view */}
            {activeTab === "graph" && (
              <div className="flex-1 relative bg-black/20">
                {graphNodes.length > 0 ? (
                  <ForceGraphView nodes={graphNodes} links={graphLinks} />
                ) : (
                  <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
                    Run an OEM → Product query to visualise relationships
                  </div>
                )}
                {/* Legend */}
                <div className="absolute bottom-4 left-4 glass rounded-xl p-3 border border-white/10">
                  <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-2">Legend</p>
                  {[["OEM", "#38bdf8"], ["Product", "#4ade80"], ["Brand", "#f472b6"], ["Technology", "#c084fc"]].map(([label, color]) => (
                    <div key={label} className="flex items-center gap-2 text-[11px] text-foreground/70">
                      <span className="h-2.5 w-2.5 rounded-full shrink-0" style={{ background: color }} />
                      {label}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
