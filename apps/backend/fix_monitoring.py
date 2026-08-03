import os

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\monitoring.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Replace the export_dashboard_data function
old_func = '''    def export_dashboard_data(self) -> Dict[str, Any]:
        """Export metrics for the Admin Dashboard."""
        logger.info("Exporting monitoring data for dashboard.")
        
        total_tokens = sum(e.usage.total_tokens for e in self.tracker.events)
        total_cost = sum(e.cost for e in self.tracker.events)
        
        # In a real scenario, this would group by date, user, agent, model, etc.
        metrics = {
            "total_events": len(self.tracker.events),
            "total_tokens": total_tokens,
            "total_cost_usd": total_cost,
            "alerts": self._check_thresholds(total_cost)
        }
        
        return metrics'''

new_func = '''    def export_dashboard_data(self) -> Dict[str, Any]:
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
        
        return metrics'''

if old_func in content:
    content = content.replace(old_func, new_func)
    with open(filepath, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("SUCCESS: Updated monitoring.py")
else:
    print("ERROR: Could not find export_dashboard_data")
