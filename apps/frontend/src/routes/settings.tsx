import { createFileRoute } from "@tanstack/react-router";
import { useCallback, useEffect, useState } from "react";
import {
  RefreshCw,
  CheckCircle2,
  XCircle,
  Loader2,
  Activity,
  Server,
  Database,
  Network,
  Layers,
  Cpu,
} from "lucide-react";

import {
  API_BASE,
  getGraphHealth,
  getHealth,
  getIngestionJobs,
  getObservability,
} from "@/lib/product-portfolio-api";
import { useWorkspace } from "@/lib/workspace-context";
import { clearMessages } from "@/lib/chat-store";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { toast } from "sonner";

export const Route = createFileRoute("/settings")({
  head: () => ({
    meta: [{ title: "Settings â€” Product Portfolio Agent" }],
  }),
  component: SettingsPage,
});

type ServiceStatus = "connected" | "disconnected" | "checking";

type ServiceCard = {
  id: string;
  label: string;
  status: ServiceStatus;
  icon: typeof Server;
  detail?: string;
};

type HealthCard = {
  label: string;
  uptime: string;
  latency: string;
  status: ServiceStatus;
};

const BUILD_VERSION = "Profolio Â· 1.0.0";

function SettingsPage() {
  const { logs } = useWorkspace();
  const [refreshing, setRefreshing] = useState(false);
  const [services, setServices] = useState<ServiceCard[]>([]);
  const [healthCards, setHealthCards] = useState<HealthCard[]>([]);
  const [envInfo, setEnvInfo] = useState({
    apiUrl: API_BASE,
    neo4jUri: "â€”",
    databaseName: "â€”",
    buildVersion: BUILD_VERSION,
  });

  const refresh = useCallback(async () => {
    setRefreshing(true);
    const started = performance.now();
    let backendStatus: ServiceStatus = "disconnected";
    let neo4jStatus: ServiceStatus = "disconnected";
    let postgresStatus: ServiceStatus = "disconnected";
    let vectorStatus: ServiceStatus = "disconnected";
    let celeryStatus: ServiceStatus = "disconnected";
    let latency = "â€”";
    let databaseName = "â€”";
    const neo4jUri = import.meta.env.VITE_NEO4J_URI ?? "Configured on backend";

    try {
      const health = await getHealth();
      backendStatus = health.status === "ok" ? "connected" : "disconnected";
      neo4jStatus = health.neo4j === "connected" ? "connected" : "disconnected";
      postgresStatus =
        typeof health.database === "string" &&
        health.database !== "unconfigured"
          ? "connected"
          : "disconnected";
      vectorStatus =
        typeof health.vector === "string" &&
        health.vector.toLowerCase().includes("ready")
          ? "connected"
          : "disconnected";
      databaseName = String(health.database ?? "â€”");
      latency = `${Math.round(performance.now() - started)} ms`;
    } catch {
      backendStatus = "disconnected";
    }

    try {
      const graph = await getGraphHealth();
      if (graph.connected) neo4jStatus = "connected";
      databaseName = graph.database ?? databaseName;
    } catch {
      /* keep health-derived status */
    }

    try {
      await getIngestionJobs();
      celeryStatus = "connected";
    } catch {
      celeryStatus = "disconnected";
    }

    setServices([
      {
        id: "backend",
        label: "Backend API",
        status: backendStatus,
        icon: Server,
        detail: API_BASE,
      },
      {
        id: "neo4j",
        label: "Neo4j",
        status: neo4jStatus,
        icon: Network,
        detail: databaseName,
      },
      {
        id: "postgres",
        label: "PostgreSQL",
        status: postgresStatus,
        icon: Database,
        detail: databaseName,
      },
      { id: "vector", label: "Vector DB", status: vectorStatus, icon: Layers },
      { id: "celery", label: "Celery Worker", status: celeryStatus, icon: Cpu },
    ]);

    setEnvInfo({
      apiUrl: API_BASE,
      neo4jUri,
      databaseName,
      buildVersion: BUILD_VERSION,
    });

    const cards: HealthCard[] = [
      {
        label: "Backend API",
        uptime: backendStatus === "connected" ? "Online" : "Offline",
        latency,
        status: backendStatus,
      },
      {
        label: "Neo4j Graph",
        uptime: neo4jStatus === "connected" ? "Online" : "Offline",
        latency,
        status: neo4jStatus,
      },
      {
        label: "Vector Search",
        uptime: vectorStatus === "connected" ? "Online" : "Offline",
        latency,
        status: vectorStatus,
      },
    ];

    try {
      const obs = await getObservability();
      if (
        typeof obs.averageResponseTimeMs === "number" &&
        obs.averageResponseTimeMs > 0
      ) {
        cards[0].latency = `${obs.averageResponseTimeMs} ms avg`;
      }
    } catch {
      /* optional */
    }

    setHealthCards(cards);
    setRefreshing(false);
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const connectedCount = services.filter(
    (s) => s.status === "connected",
  ).length;

  return (
    <div className="mx-auto max-w-6xl px-6 py-8 space-y-6">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-foreground">
            Settings
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            System status, service health, and environment information.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-3 py-1.5 text-xs">
            <Activity className="h-3.5 w-3.5 text-tata-blue" />
            {connectedCount}/{services.length || 5} services connected
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={refresh}
            disabled={refreshing}
            className="gap-1.5"
          >
            <RefreshCw
              className={cn("h-3.5 w-3.5", refreshing && "animate-spin")}
            />
            Refresh
          </Button>
        </div>
      </header>

      <section>
        <SectionTitle title="System Status" />
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {(services.length ? services : PLACEHOLDER_SERVICES).map(
            (service) => (
              <StatusCard
                key={service.id}
                service={service}
                loading={refreshing}
              />
            ),
          )}
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div>
          <SectionTitle title="Environment Information" />
          <div className="elev-card divide-y divide-border">
            <EnvRow label="API URL" value={envInfo.apiUrl} mono />
            <EnvRow label="Neo4j URI" value={envInfo.neo4jUri} mono />
            <EnvRow label="Database Name" value={envInfo.databaseName} />
            <EnvRow label="Build Version" value={envInfo.buildVersion} />
          </div>
        </div>

        <div>
          <SectionTitle title="Service Health" />
          <div className="grid gap-3">
            {(healthCards.length ? healthCards : PLACEHOLDER_HEALTH).map(
              (card) => (
                <div key={card.label} className="elev-card p-4">
                  <div className="flex items-center justify-between">
                    <div className="text-sm font-medium text-foreground">
                      {card.label}
                    </div>
                    <StatusPill status={card.status} />
                  </div>
                  <div className="mt-3 grid grid-cols-2 gap-3 text-xs">
                    <div>
                      <div className="text-muted-foreground">Uptime</div>
                      <div className="mt-0.5 font-medium text-foreground">
                        {card.uptime}
                      </div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Latency</div>
                      <div className="mt-0.5 font-medium text-foreground tabular-nums">
                        {card.latency}
                      </div>
                    </div>
                  </div>
                </div>
              ),
            )}
          </div>
        </div>
      </section>

      <section>
        <SectionTitle title="System Logs" />
        <div className="elev-card p-4">
          <div className="rounded-lg bg-[#0F172A] text-[#E2E8F0] p-3 font-mono text-xs h-64 overflow-y-auto">
            {logs.slice(-80).map((log) => (
              <div key={log.id} className="py-0.5">
                <span className="text-slate-500">
                  [{new Date(log.timestamp).toLocaleTimeString()}]
                </span>{" "}
                <span
                  className={cn(
                    log.level === "error" && "text-red-400",
                    log.level === "success" && "text-emerald-400",
                    log.level === "warn" && "text-amber-400",
                  )}
                >
                  {log.message}
                </span>
              </div>
            ))}
            {!logs.length && (
              <div className="text-slate-500">
                No logs yet â€” interact with chat or portfolio to populate.
              </div>
            )}
          </div>
        </div>
      </section>

      <section className="elev-card p-5">
        <div className="text-sm font-medium text-foreground">Local data</div>
        <p className="mt-1 text-xs text-muted-foreground">
          Your conversation is stored in this browser only.
        </p>
        <Button
          variant="outline"
          size="sm"
          className="mt-3"
          onClick={() => {
            clearMessages();
            toast.success("Local chat history cleared");
          }}
        >
          Clear local chat history
        </Button>
      </section>
    </div>
  );
}

const PLACEHOLDER_SERVICES: ServiceCard[] = [
  { id: "backend", label: "Backend API", status: "checking", icon: Server },
  { id: "neo4j", label: "Neo4j", status: "checking", icon: Network },
  { id: "postgres", label: "PostgreSQL", status: "checking", icon: Database },
  { id: "vector", label: "Vector DB", status: "checking", icon: Layers },
  { id: "celery", label: "Celery Worker", status: "checking", icon: Cpu },
];

const PLACEHOLDER_HEALTH: HealthCard[] = [
  {
    label: "Backend API",
    uptime: "Checkingâ€¦",
    latency: "â€”",
    status: "checking",
  },
  {
    label: "Neo4j Graph",
    uptime: "Checkingâ€¦",
    latency: "â€”",
    status: "checking",
  },
  {
    label: "Vector Search",
    uptime: "Checkingâ€¦",
    latency: "â€”",
    status: "checking",
  },
];

function SectionTitle({ title }: { title: string }) {
  return (
    <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
      {title}
    </h2>
  );
}

function StatusCard({
  service,
  loading,
}: {
  service: ServiceCard;
  loading: boolean;
}) {
  const Icon = service.icon;
  return (
    <div className="elev-card p-4">
      <div className="flex items-start justify-between gap-2">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-tata-blue/10 text-tata-blue">
          <Icon className="h-4 w-4" />
        </div>
        <StatusPill
          status={
            loading && service.status !== "connected"
              ? "checking"
              : service.status
          }
        />
      </div>
      <div className="mt-3 text-sm font-medium text-foreground">
        {service.label}
      </div>
      {service.detail && (
        <div className="mt-1 text-xs text-muted-foreground truncate">
          {service.detail}
        </div>
      )}
    </div>
  );
}

function StatusPill({ status }: { status: ServiceStatus }) {
  if (status === "checking") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-muted px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
        <Loader2 className="h-3 w-3 animate-spin" /> Checking
      </span>
    );
  }
  if (status === "connected") {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-tata-ev/10 px-2 py-0.5 text-[10px] font-medium text-tata-ev">
        <CheckCircle2 className="h-3 w-3" /> Connected
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-full bg-destructive/10 px-2 py-0.5 text-[10px] font-medium text-destructive">
      <XCircle className="h-3 w-3" /> Disconnected
    </span>
  );
}

function EnvRow({
  label,
  value,
  mono,
}: {
  label: string;
  value: string;
  mono?: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-4 px-5 py-3.5">
      <div className="text-sm text-muted-foreground">{label}</div>
      <div
        className={cn(
          "text-sm text-foreground text-right break-all",
          mono && "font-mono text-xs",
        )}
      >
        {value}
      </div>
    </div>
  );
}
