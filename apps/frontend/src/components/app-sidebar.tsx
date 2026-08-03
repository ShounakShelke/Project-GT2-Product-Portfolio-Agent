import { Link, useRouterState } from "@tanstack/react-router";
import {
  MessageSquare,
  LayoutDashboard,
  Network,
  FlaskConical,
  Info,
  Settings,
  Zap,
  RotateCcw,
  SlidersHorizontal,
} from "lucide-react";
import { useState, useEffect } from "react";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { DollarSign, Activity, RefreshCw, Settings2 } from "lucide-react";

import logoImg from "../assets/logo.png";
import {
  Sidebar,
  SidebarContent,
  SidebarGroup,
  SidebarGroupContent,
  SidebarGroupLabel,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar";

const nav = [
  {
    title: "Agent-Chat",
    url: "/",
    icon: MessageSquare,
    description: "Chatbot",
  },
  { title: "Portfolio Generator", url: "/portfolio", icon: LayoutDashboard },
  { title: "Knowledge Graph", url: "/knowledge-graph", icon: Network },
  { title: "Test Center", url: "/test-center", icon: FlaskConical },
  { title: "About", url: "/about", icon: Info },
  { title: "Settings", url: "/settings", icon: Settings },
] as const;

export function AppSidebar() {
  const currentPath = useRouterState({ select: (r) => r.location.pathname });

  return (
    <Sidebar collapsible="icon" className="border-r border-sidebar-border">
      <SidebarHeader className="px-4 pt-5 pb-3">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-10 w-12 items-center justify-center rounded overflow-hidden shadow-sm">
            <img src={logoImg} alt="TML Logo" className="w-full h-full object-cover" />
          </div>
          <div className="min-w-0 group-data-[collapsible=icon]:hidden">
            <div className="text-sm font-semibold leading-tight text-foreground truncate">
              Profolio
            </div>
          </div>
        </Link>
      </SidebarHeader>

      <SidebarContent className="px-2">
        <SidebarGroup>
          <SidebarGroupLabel className="text-[11px] uppercase tracking-wider text-muted-foreground">
            Workspace
          </SidebarGroupLabel>
          <SidebarGroupContent>
            <SidebarMenu>
              {nav.map((item) => {
                const active =
                  item.url === "/"
                    ? currentPath === "/"
                    : currentPath.startsWith(item.url);
                return (
                  <SidebarMenuItem key={item.url}>
                    <SidebarMenuButton
                      asChild
                      isActive={active}
                      tooltip={item.title}
                      className="data-[active=true]:bg-sidebar-accent data-[active=true]:text-sidebar-accent-foreground data-[active=true]:font-medium"
                    >
                      <Link to={item.url} className="flex items-center gap-2.5">
                        <item.icon className="h-4 w-4 shrink-0" />
                        <span>{item.title}</span>
                      </Link>
                    </SidebarMenuButton>
                  </SidebarMenuItem>
                );
              })}
            </SidebarMenu>
          </SidebarGroupContent>
        </SidebarGroup>
      </SidebarContent>

      {/* Token Monitor Panel */}
      <TokenMonitorPanel />
    </Sidebar>
  );
}

const API_BASE = "http://localhost:8000";

function TokenMonitorPanel() {
  const [llmMetrics, setLlmMetrics] = useState({ total_tokens: 0, prompt_tokens: 0, completion_tokens: 0, estimated_cost: 0 });
  const [searchMetrics, setSearchMetrics] = useState({ searches: 0, api_requests: 0, estimated_cost: 0 });
  const [limits, setLimits] = useState({ max_session_tokens: 50000, max_searches: 100 });
  const [showLimits, setShowLimits] = useState(false);
  const [limitInput, setLimitInput] = useState({ tokens: "", searches: "" });
  const [sessionId] = useState("default");
  const [trackingSolution, setTrackingSolution] = useState<{ name: string; positioning: string; dashboard: string } | null>(null);

  const fetchMetrics = async () => {
    try {
      const [tokRes, searchRes] = await Promise.all([
        fetch(`${API_BASE}/metrics/tokens?session_id=${sessionId}`),
        fetch(`${API_BASE}/metrics/websearch?session_id=${sessionId}`),
      ]);
      const tokData = await tokRes.json();
      const searchData = await searchRes.json();
      setLlmMetrics({
        total_tokens: tokData.session?.total_tokens ?? 0,
        prompt_tokens: tokData.session?.prompt_tokens ?? 0,
        completion_tokens: tokData.session?.completion_tokens ?? 0,
        estimated_cost: tokData.session?.estimated_cost ?? 0,
      });
      setSearchMetrics({
        searches: searchData.session?.searches ?? 0,
        api_requests: searchData.session?.api_requests ?? 0,
        estimated_cost: searchData.session?.estimated_cost ?? 0,
      });
      setTrackingSolution(tokData.tracking_solution ?? searchData.tracking_solution ?? null);
    } catch {}
  };

  const fetchLimits = async () => {
    try {
      const res = await fetch(`${API_BASE}/metrics/limits`);
      const data = await res.json();
      if (data) {
        setLimits({
          max_session_tokens: data.max_session_tokens ?? 50000,
          max_searches: data.max_searches ?? 100,
        });
      }
    } catch {}
  };

  const resetSession = async () => {
    try {
      await fetch(`${API_BASE}/metrics/session/${sessionId}`, { method: "DELETE" });
      await fetchMetrics();
    } catch {}
  };

  const saveLimits = async () => {
    try {
      await fetch(`${API_BASE}/metrics/limits`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          max_session_tokens: parseInt(limitInput.tokens) || limits.max_session_tokens,
          max_searches: parseInt(limitInput.searches) || limits.max_searches,
          // carry-over defaults for other fields
          max_tokens_per_request: 4000,
          max_daily_tokens: 100000,
          max_monthly_budget: 50.0,
          max_pages: 500,
          max_api_calls: 1000,
          daily_search_budget: 10.0,
        }),
      });
      setShowLimits(false);
      await fetchLimits();
    } catch {}
  };

  useEffect(() => {
    fetchMetrics();
    fetchLimits();
    // Poll every 10s for near-real-time updates after each query
    const interval = setInterval(fetchMetrics, 10000);
    return () => clearInterval(interval);
  }, []);

  const tokenPct = Math.min((llmMetrics.total_tokens / limits.max_session_tokens) * 100, 100);
  const searchPct = Math.min((searchMetrics.searches / limits.max_searches) * 100, 100);

  const barColor = (pct: number) =>
    pct > 90 ? "bg-destructive" : pct > 75 ? "bg-amber-500" : "bg-primary";

  return (
    <div className="border-t p-4 flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground flex items-center gap-2">
          <Activity className="h-3 w-3" /> Token Monitor
        </h4>
        <div className="flex items-center gap-1">
          <Button
            variant="ghost" size="icon"
            className="h-5 w-5 rounded-full hover:bg-muted"
            onClick={resetSession} title="Reset session"
          >
            <RefreshCw className="h-3 w-3 text-muted-foreground" />
          </Button>
          <Button
            variant="ghost" size="icon"
            className="h-5 w-5 rounded-full hover:bg-muted"
            onClick={() => {
              setShowLimits(!showLimits);
              setLimitInput({
                tokens: String(limits.max_session_tokens),
                searches: String(limits.max_searches),
              });
            }}
            title="Configure limits"
          >
            <Settings2 className="h-3 w-3 text-muted-foreground" />
          </Button>
        </div>
      </div>

      {/* LLM Token Usage */}
      <div className="flex flex-col gap-1.5">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-medium text-muted-foreground flex items-center gap-1.5">
            <Zap className="h-3 w-3 text-violet-500" />
            LLM Token Usage
          </span>
          <span className="text-[11px] font-semibold text-foreground tabular-nums">
            {llmMetrics.total_tokens.toLocaleString()}
            <span className="text-muted-foreground font-normal"> / {limits.max_session_tokens.toLocaleString()}</span>
          </span>
        </div>
        <Progress value={tokenPct} className="h-1.5" indicatorColor={barColor(tokenPct)} />
        <div className="flex justify-between text-[10px] text-muted-foreground">
          <span>Prompt: {llmMetrics.prompt_tokens.toLocaleString()}</span>
          <span>Output: {llmMetrics.completion_tokens.toLocaleString()}</span>
          <span>${llmMetrics.estimated_cost.toFixed(4)}</span>
        </div>
      </div>

      {/* Websearch API Usage */}
      <div className="flex flex-col gap-1.5">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-medium text-muted-foreground flex items-center gap-1.5">
            <SlidersHorizontal className="h-3 w-3 text-sky-500" />
            Websearch API Usage
          </span>
          <span className="text-[11px] font-semibold text-foreground tabular-nums">
            {searchMetrics.searches.toLocaleString()}
            <span className="text-muted-foreground font-normal"> / {limits.max_searches.toLocaleString()}</span>
          </span>
        </div>
        <Progress value={searchPct} className="h-1.5" indicatorColor={barColor(searchPct)} />
        <div className="flex justify-between text-[10px] text-muted-foreground">
          <span>Searches: {searchMetrics.searches}</span>
          <span>API calls: {searchMetrics.api_requests}</span>
          <span>${searchMetrics.estimated_cost.toFixed(4)}</span>
        </div>
      </div>

      {trackingSolution && (
        <div className="rounded border bg-muted/40 p-2 text-[10px] leading-snug text-muted-foreground">
          <div className="font-semibold text-foreground">{trackingSolution.name}</div>
          <div>{trackingSolution.positioning}</div>
          <div>{trackingSolution.dashboard}</div>
        </div>
      )}

      {/* Limits Editor */}
      {showLimits && (
        <div className="mt-1 p-3 bg-muted/50 rounded-lg border space-y-3">
          <div className="space-y-1.5">
            <label className="text-xs font-medium">LLM Token Limit (session)</label>
            <input
              type="number"
              className="w-full h-7 px-2 text-xs rounded border bg-background"
              value={limitInput.tokens}
              onChange={(e) => setLimitInput({ ...limitInput, tokens: e.target.value })}
            />
          </div>
          <div className="space-y-1.5">
            <label className="text-xs font-medium">Websearch Request Limit</label>
            <input
              type="number"
              className="w-full h-7 px-2 text-xs rounded border bg-background"
              value={limitInput.searches}
              onChange={(e) => setLimitInput({ ...limitInput, searches: e.target.value })}
            />
          </div>
          <div className="flex justify-end gap-2 pt-1">
            <Button variant="ghost" size="sm" className="h-6 text-[10px]" onClick={() => setShowLimits(false)}>
              Cancel
            </Button>
            <Button size="sm" className="h-6 text-[10px]" onClick={saveLimits}>
              Save
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}



