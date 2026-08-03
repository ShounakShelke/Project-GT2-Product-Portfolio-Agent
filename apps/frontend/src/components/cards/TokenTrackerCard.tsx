import React, { useEffect, useState } from "react";

interface TrackingSolution {
  name: string;
  positioning: string;
  llm_monitoring: string;
  web_search_monitoring: string;
  dashboard: string;
}

interface Metrics {
  session: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
    estimated_cost: number;
    searches: number;
    pages_scraped: number;
    api_requests: number;
    search_cost: number;
  };
  today_total_tokens: number;
  tracking_solution?: TrackingSolution;
}

export function TokenTrackerCard() {
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [expanded, setExpanded] = useState(false);

  const fetchMetrics = async () => {
    try {
      const [tokenRes, webRes] = await Promise.all([
        fetch("http://localhost:8000/metrics/tokens?session_id=default"),
        fetch("http://localhost:8000/metrics/websearch?session_id=default")
      ]);
      const tokenData = await tokenRes.json();
      const webData = await webRes.json();

      setMetrics({
        session: {
          ...tokenData.session,
          ...webData.session,
          search_cost: webData.session?.estimated_cost ?? 0,
        },
        today_total_tokens: tokenData.today_total_tokens,
        tracking_solution: tokenData.tracking_solution ?? webData.tracking_solution,
      });
    } catch (e) {
      console.error("Failed to fetch metrics", e);
    }
  };

  useEffect(() => {
    fetchMetrics();
    const interval = setInterval(fetchMetrics, 5000);
    return () => clearInterval(interval);
  }, []);

  if (!metrics) return null;

  return (
    <div className="absolute top-4 right-4 bg-gray-800 text-xs p-3 rounded shadow-lg border border-gray-700 z-50 max-w-xs">
      <div className="flex justify-between items-center mb-2">
        <span className="font-bold">Token Tracker</span>
        <div className="flex space-x-2">
          <button onClick={fetchMetrics} className="text-blue-400 hover:text-blue-300">Refresh</button>
          <button onClick={() => setExpanded(!expanded)} className="text-gray-400 hover:text-white">
            {expanded ? "Hide" : "Show"}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <div className="text-gray-400">LLM Tokens</div>
          <div>{metrics.session.total_tokens.toLocaleString()}</div>
        </div>
        <div>
          <div className="text-gray-400">LLM Cost</div>
          <div>${metrics.session.estimated_cost.toFixed(4)}</div>
        </div>
      </div>

      {expanded && (
        <div className="mt-2 pt-2 border-t border-gray-700 space-y-2">
          <div>
            <span className="text-gray-400">Prompt / Output: </span>
            {metrics.session.prompt_tokens} / {metrics.session.completion_tokens}
          </div>
          <div>
            <span className="text-gray-400">Today's Usage: </span>
            {metrics.today_total_tokens.toLocaleString()} tokens
          </div>

          <div className="pt-2">
            <span className="font-bold text-gray-300">Web Search</span>
            <div className="grid grid-cols-2 gap-2 mt-1">
              <div>Searches: {metrics.session.searches}</div>
              <div>Pages: {metrics.session.pages_scraped}</div>
              <div>API calls: {metrics.session.api_requests}</div>
              <div>Cost: ${metrics.session.search_cost.toFixed(4)}</div>
            </div>
          </div>

          {metrics.tracking_solution && (
            <div className="pt-2 border-t border-gray-700 text-gray-300 space-y-1">
              <div className="font-bold">{metrics.tracking_solution.name}</div>
              <div>{metrics.tracking_solution.llm_monitoring}</div>
              <div>{metrics.tracking_solution.web_search_monitoring}</div>
              <div>{metrics.tracking_solution.dashboard}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
