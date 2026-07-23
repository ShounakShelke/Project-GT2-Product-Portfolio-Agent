import { createFileRoute } from "@tanstack/react-router";
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ComponentType,
} from "react";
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
  runCypherQuery,
  type GraphHealth,
} from "@/lib/product-portfolio-api";
import { cypherPresets, CypherPreset } from "@/data/cypherPresets";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const presetsByCategory = cypherPresets.reduce(
  (acc, preset) => {
    if (!acc[preset.category]) acc[preset.category] = [];
    acc[preset.category].push(preset);
    return acc;
  },
  {} as Record<string, CypherPreset[]>,
);

export const Route = createFileRoute("/knowledge-graph")({
  head: () => ({
    meta: [{ title: "Knowledge Graph â€” Product Portfolio Agent" }],
  }),
  component: KnowledgeGraphPage,
});

type CypherPrimitive = string | number | boolean | null;
type SerializedNode = {
  _type: "node";
  id: string | number;
  labels?: string[];
  properties?: Record<string, unknown>;
};
type SerializedRelationship = {
  _type: "relationship";
  start: string | number;
  end: string | number;
  type?: string;
  properties?: Record<string, unknown>;
};
type CypherValue =
  | CypherPrimitive
  | SerializedNode
  | SerializedRelationship
  | CypherValue[]
  | Record<string, unknown>;
type CypherRow = Record<string, CypherValue>;
type GraphNode = {
  id: string;
  name: string;
  label: string;
  properties?: Record<string, unknown>;
};
type GraphLink = { source: string; target: string; type: string };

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
    query:
      "MATCH (o:OEM)\nRETURN o.name AS name, o.country AS country\nLIMIT 30",
  },
  {
    label: "OEM â†’ Products",
    query:
      "MATCH (o:OEM)-[:MAKES]->(p:Product)\nRETURN o.name AS oem, p.name AS product, p.category AS category\nORDER BY o.name\nLIMIT 40",
  },
];

function ForceGraphView({
  nodes,
  links,
}: {
  nodes: GraphNode[];
  links: GraphLink[];
}) {
  const [Fg, setFg] = useState<ComponentType<Record<string, unknown>> | null>(
    null,
  );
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
        nodeLabel={(n: GraphNode) => `${n.name} [${n.label}]`}
        nodeColor={(n: GraphNode) =>
          NODE_COLORS[n.label] ?? NODE_COLORS.default
        }
        nodeRelSize={7}
        linkColor={() => "#94A3B8"}
        linkWidth={1.5}
        linkDirectionalArrowLength={4}
        linkDirectionalArrowRelPos={1}
        linkLabel={(l: GraphLink) => l.type}
        onNodeClick={(node: GraphNode) => {
          toast.info(node.name, {
            description: `Label: ${node.label}\nProps: ${JSON.stringify(node.properties).slice(0, 100)}...`,
          });
        }}
      />
    </div>
  );
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isSerializedNode(value: unknown): value is SerializedNode {
  return isRecord(value) && value._type === "node";
}

function isSerializedRelationship(
  value: unknown,
): value is SerializedRelationship {
  return isRecord(value) && value._type === "relationship";
}

function formatCypherObject(val: CypherValue): React.ReactNode {
  if (val === null || val === undefined)
    return <span className="text-muted-foreground italic">null</span>;
  if (typeof val !== "object") return String(val);

  if (isSerializedNode(val)) {
    const labels = val.labels?.join(":") || "";
    const props = Object.entries(val.properties || {})
      .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
      .join(", ");
    return (
      <span className="text-tata-blue">
        (:{labels} {"{"}
        {props}
        {"}"})
      </span>
    );
  }

  if (isSerializedRelationship(val)) {
    const props =
      Object.keys(val.properties || {}).length > 0
        ? ` {${Object.entries(val.properties)
            .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
            .join(", ")}}`
        : "";
    return (
      <span className="text-tata-ev">
        -[{val.type ? `:${val.type}` : ""}
        {props}]-&gt;
      </span>
    );
  }

  if (Array.isArray(val)) {
    return (
      <div className="flex flex-col gap-1">
        {val.map((v, i) => (
          <div key={i}>{formatCypherObject(v)}</div>
        ))}
      </div>
    );
  }

  return JSON.stringify(val);
}

function ResultTable({ rows }: { rows: CypherRow[] }) {
  if (rows.length === 0) {
    return (
      <div className="py-8 text-center text-sm text-muted-foreground">
        Query returned 0 rows
      </div>
    );
  }

  const cols = Object.keys(rows[0]);
  return (
    <div className="overflow-auto">
      <table className="w-full min-w-max border-collapse text-left text-xs">
        <thead>
          <tr className="border-b border-border bg-muted/40">
            {cols.map((col) => (
              <th
                key={col}
                className="whitespace-nowrap px-4 py-2.5 font-semibold text-tata-blue"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, ri) => (
            <tr
              key={ri}
              className="border-b border-border align-top odd:bg-muted/20 hover:bg-tata-blue/5"
            >
              {cols.map((col) => (
                <td key={col} className="px-4 py-2 text-foreground font-mono">
                  {formatCypherObject(row[col])}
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
  const nodesMap = new Map<
    string,
    {
      id: string;
      name: string;
      label: string;
      properties?: Record<string, unknown>;
    }
  >();
  const links: { source: string; target: string; type: string }[] = [];

  const addNode = (n: unknown) => {
    if (isSerializedNode(n)) {
      const id = String(n.id);
      if (!nodesMap.has(id)) {
        nodesMap.set(id, {
          id,
          name:
            n.properties?.name ||
            n.properties?.model_name ||
            n.properties?.title ||
            id,
          label: n.labels?.[0] || "Node",
          properties: n.properties,
        });
      }
    }
  };

  const traverse = (obj: unknown) => {
    if (!obj) return;
    if (isSerializedNode(obj)) addNode(obj);
    else if (isSerializedRelationship(obj)) {
      links.push({
        source: String(obj.start),
        target: String(obj.end),
        type: obj.type || "RELATED",
      });
    } else if (Array.isArray(obj)) {
      obj.forEach(traverse);
    } else if (isRecord(obj)) {
      Object.values(obj).forEach(traverse);
    }
  };

  data.forEach((row) => traverse(row));

  return { nodes: Array.from(nodesMap.values()), links };
}

function KnowledgeGraphPage() {
  const [health, setHealth] = useState<GraphHealth | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);
  const [query, setQuery] = useState(cypherPresets[0]?.cypher || "");
  const [rows, setRows] = useState<CypherRow[]>([]);
  const [queryRunning, setQueryRunning] = useState(false);
  const [graphNodes, setGraphNodes] = useState<
    { id: string; name: string; label: string }[]
  >([]);
  const [graphLinks, setGraphLinks] = useState<
    { source: string; target: string; type: string }[]
  >([]);
  const [relFilter, setRelFilter] = useState<string>("all");
  const [selectedNode, setSelectedNode] = useState<{
    id: string;
    name: string;
    label: string;
  } | null>(null);

  const [openCategories, setOpenCategories] = useState<Record<string, boolean>>(
    { "Graph Health": true },
  );
  const [recentQueries, setRecentQueries] = useState<string[]>([]);

  useEffect(() => {
    const recent = localStorage.getItem("recentCypherQueries");
    if (recent) {
      try {
        setRecentQueries(JSON.parse(recent));
      } catch {
        localStorage.removeItem("recentCypherQueries");
      }
    }
  }, []);

  const toggleCategory = (cat: string) => {
    setOpenCategories((prev) => ({ ...prev, [cat]: !prev[cat] }));
  };

  const checkHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const data = await getGraphHealth();
      setHealth(data);
    } catch {
      setHealth({
        connected: false,
        error: "Backend not reachable â€” ensure FastAPI is running",
      });
    } finally {
      setHealthLoading(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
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
      toast.success(
        `${data.length} row${data.length !== 1 ? "s" : ""} returned`,
      );

      setRecentQueries((prev) => {
        const q = query.trim();
        const unique = [q, ...prev.filter((item) => item !== q)].slice(0, 10);
        localStorage.setItem("recentCypherQueries", JSON.stringify(unique));
        return unique;
      });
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
            <h1 className="text-lg font-semibold text-foreground">
              Knowledge Graph
            </h1>
          </div>

          <div className="flex items-center gap-2">
            {healthLoading ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin text-muted-foreground" />
            ) : health?.connected ? (
              <div className="flex items-center gap-1.5 rounded-full bg-tata-ev/10 px-3 py-1 border border-tata-ev/30">
                <CheckCircle2 className="h-3 w-3 text-tata-ev" />
                <span className="text-[11px] font-semibold text-tata-ev">
                  Neo4j Connected
                </span>
              </div>
            ) : (
              <div className="flex items-center gap-1.5 rounded-full bg-destructive/10 px-3 py-1 border border-destructive/30">
                <AlertCircle className="h-3 w-3 text-destructive" />
                <span className="text-[11px] font-semibold text-destructive">
                  Neo4j Disconnected
                </span>
              </div>
            )}
            <Button
              variant="outline"
              size="sm"
              onClick={checkHealth}
              disabled={healthLoading}
              className="h-8 gap-1.5"
            >
              <RefreshCw
                className={cn("h-3.5 w-3.5", healthLoading && "animate-spin")}
              />
              Refresh
            </Button>
          </div>

          <div className="ml-auto flex flex-wrap items-center gap-4 text-xs text-muted-foreground">
            <span>Database: {health?.database ?? "â€”"}</span>
            <span>Nodes: {health?.nodeCount ?? "â€”"}</span>
            <span>Relationships: {health?.relationshipCount ?? "â€”"}</span>
            <span className="font-mono">{API_BASE}</span>
          </div>
        </div>
      </div>

      <div className="flex min-h-0 flex-1 flex-col lg:flex-row">
        <aside className="w-full shrink-0 border-b border-border bg-card p-4 lg:w-72 lg:border-b-0 lg:border-r flex flex-col gap-4">
          <div>
            <div className="text-xs uppercase tracking-wider text-muted-foreground mb-2 font-semibold">
              Preset queries
            </div>
            <div className="space-y-2 max-h-96 overflow-y-auto pr-2">
              {Object.entries(presetsByCategory).map(([category, items]) => (
                <div
                  key={category}
                  className="border border-border rounded-md overflow-hidden bg-white"
                >
                  <button
                    onClick={() => toggleCategory(category)}
                    className="w-full flex items-center justify-between px-3 py-2 bg-muted/30 text-xs font-semibold text-foreground hover:bg-muted/50 transition"
                  >
                    {category}
                    <ChevronDown
                      className={cn(
                        "h-3.5 w-3.5 transition-transform",
                        openCategories[category] && "rotate-180",
                      )}
                    />
                  </button>
                  {openCategories[category] && (
                    <div className="flex flex-col border-t border-border">
                      {items.map((p) => (
                        <button
                          key={p.id}
                          type="button"
                          onClick={() => setQuery(p.cypher)}
                          className="w-full text-left px-3 py-2 text-xs transition border-b border-border last:border-b-0 hover:bg-tata-blue/5 focus:bg-tata-blue/5"
                        >
                          <div className="font-medium text-tata-blue">
                            {p.title}
                          </div>
                          <div
                            className="text-[10px] text-muted-foreground mt-0.5 line-clamp-1"
                            title={p.description}
                          >
                            {p.description}
                          </div>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
          {recentQueries.length > 0 && (
            <div>
              <div className="text-xs uppercase tracking-wider text-muted-foreground mb-2 font-semibold flex items-center justify-between">
                Recent Queries
                <button
                  onClick={() => {
                    setRecentQueries([]);
                    localStorage.removeItem("recentCypherQueries");
                  }}
                  className="text-[10px] text-destructive hover:underline"
                >
                  Clear
                </button>
              </div>
              <div className="space-y-1 max-h-48 overflow-y-auto">
                {recentQueries.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => setQuery(q)}
                    className="w-full text-left px-2 py-1.5 text-[11px] rounded bg-muted/30 hover:bg-muted/70 truncate text-muted-foreground border border-transparent hover:border-border transition"
                    title={q}
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}
        </aside>

        <div className="flex min-h-0 flex-1 flex-col xl:flex-row">
          <div className="flex min-h-0 flex-1 flex-col border-b border-border xl:border-b-0 xl:border-r">
            <div className="flex items-center gap-2 border-b border-border px-4 py-2">
              <Code2 className="h-4 w-4 text-tata-blue" />
              <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Cypher editor
              </span>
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
              <Button
                onClick={runQuery}
                disabled={queryRunning || !query.trim()}
                className="btn-brand gap-2"
              >
                {queryRunning ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Runningâ€¦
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
                  Executing Cypherâ€¦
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
          <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Graph visualization
          </span>
          <div className="flex gap-4 text-xs text-muted-foreground">
            <span>Visible nodes: {stats.nodes}</span>
            <span>Visible edges: {stats.relationships}</span>
          </div>
        </div>
        <div className="relative h-72">
          <ForceGraphView nodes={graphNodes} links={filteredLinks} />
          <div className="absolute bottom-3 left-3 rounded-lg border border-border bg-white/95 p-3 shadow-sm">
            <div className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-2">
              Legend
            </div>
            {[
              ["OEM", "#4F84C4"],
              ["Product", "#FF9900"],
              ["Category", "#12C6B3"],
            ].map(([label, color]) => (
              <div
                key={label}
                className="flex items-center gap-2 text-[11px] text-foreground"
              >
                <span
                  className="h-2.5 w-2.5 rounded-full"
                  style={{ background: color }}
                />
                {label}
              </div>
            ))}
          </div>
          {selectedNode && (
            <div className="absolute top-3 right-3 w-64 rounded-lg border border-border bg-white p-4 shadow-sm">
              <div className="flex items-start justify-between">
                <div>
                  <div className="text-xs text-muted-foreground">
                    {selectedNode.label}
                  </div>
                  <div className="text-sm font-semibold">
                    {selectedNode.name}
                  </div>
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
