import React, { useEffect, useState } from "react";

export function TokenDashboard() {
  const [metrics, setMetrics] = useState({
    total_events: 0,
    total_tokens: 0,
    total_cost_usd: 0,
    alerts: []
  });

  useEffect(() => {
    // Stub for fetching monitoring metrics from backend API
    fetch("/api/admin/metrics")
      .then((res) => res.json())
      .then((data) => setMetrics(data))
      .catch((err) => console.error("Failed to fetch metrics", err));
  }, []);

  return (
    <div className="p-6 bg-white rounded-lg shadow-md border">
      <h2 className="text-xl font-bold mb-4">Token Monitoring Dashboard</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="p-4 bg-blue-50 border border-blue-200 rounded-md">
          <div className="text-sm text-blue-600 font-semibold uppercase">Total Events</div>
          <div className="text-3xl font-bold">{metrics.total_events}</div>
        </div>
        <div className="p-4 bg-green-50 border border-green-200 rounded-md">
          <div className="text-sm text-green-600 font-semibold uppercase">Total Tokens</div>
          <div className="text-3xl font-bold">{metrics.total_tokens.toLocaleString()}</div>
        </div>
        <div className="p-4 bg-purple-50 border border-purple-200 rounded-md">
          <div className="text-sm text-purple-600 font-semibold uppercase">Est. Cost (USD)</div>
          <div className="text-3xl font-bold">${metrics.total_cost_usd.toFixed(4)}</div>
        </div>
      </div>

      {metrics.alerts.length > 0 && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-md">
          <h3 className="text-red-700 font-bold mb-2">Active Alerts</h3>
          <ul className="list-disc pl-5 text-red-600 text-sm">
            {metrics.alerts.map((alert, idx) => (
              <li key={idx}>{alert}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
