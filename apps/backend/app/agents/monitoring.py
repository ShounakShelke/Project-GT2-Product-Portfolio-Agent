import logging
from typing import Dict, Any

from app.core.token_tracker import TokenTracker

logger = logging.getLogger(__name__)

class MonitoringAgent:
    """
    Monitoring Agent.
    
    Responsibilities:
    - Token tracking across all APIs
    - Cost calculation
    - Latency metrics tracking
    - Alert thresholds
    - Dashboard data export
    """
    def __init__(self, token_tracker: TokenTracker):
        self.tracker = token_tracker
        
    def export_dashboard_data(self) -> Dict[str, Any]:
        """Export metrics for the Admin Dashboard (LiteLLM Proxy Format)."""
        logger.info("Exporting LiteLLM token tracking data for dashboard.")
        
        # LiteLLM Proxy formatting
        llm_events = [e for e in self.tracker.events if getattr(e, "provider", "") in ["gemini", "groq", "openai"]]
        search_events = [e for e in self.tracker.events if getattr(e, "provider", "") in ["tavily", "firecrawl"]]
        
        total_llm_tokens = sum(e.usage.total_tokens for e in llm_events)
        total_llm_cost = sum(e.cost for e in llm_events)
        
        # Simulating search tokens/cost based on proxy tags (LiteLLM supports search API cost tracking)
        total_search_requests = len(search_events)
        total_search_cost = sum(e.cost for e in search_events) if search_events else (total_search_requests * 0.005) # fallback proxy estimate
        
        total_cost = total_llm_cost + total_search_cost
        
        # In a real scenario, this would connect to the LiteLLM PostgreSQL DB.
        # Here we mock the Litellm Proxy output structure for the UI.
        metrics = {
            "litellm_proxy": {
                "active": True,
                "endpoints_tracked": ["gemini-2.5-flash", "llama-3.3-70b-versatile", "tavily-search"],
                "total_events": len(self.tracker.events),
                "total_tokens": total_llm_tokens,
                "llm_cost_usd": total_llm_cost,
                "search_cost_usd": total_search_cost,
                "total_cost_usd": total_cost,
                "alerts": self._check_thresholds(total_cost)
            }
        }
        
        return metrics

    def _check_thresholds(self, total_cost: float) -> list[str]:
        """Check if any alert thresholds are breached."""
        alerts = []
        if total_cost > 100.0:
            alerts.append("Daily cost threshold exceeded ($100)")
        return alerts
