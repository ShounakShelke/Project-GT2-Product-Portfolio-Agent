import asyncio
from app.agents.monitoring import MonitoringAgent

class MockUsage:
    def __init__(self, total_tokens):
        self.total_tokens = total_tokens

class MockEvent:
    def __init__(self, provider, tokens, cost):
        self.provider = provider
        self.usage = MockUsage(tokens)
        self.cost = cost

class MockTracker:
    def __init__(self):
        self.events = [
            MockEvent("gemini", 1500, 0.005),
            MockEvent("tavily", 0, 0.005),
            MockEvent("groq", 2000, 0.008)
        ]

async def test_monitoring():
    tracker = MockTracker()
    agent = MonitoringAgent(tracker)
    metrics = agent.export_dashboard_data()
    print("--- Token Monitor Output (LiteLLM Format) ---")
    import json
    print(json.dumps(metrics, indent=2))
    
if __name__ == "__main__":
    asyncio.run(test_monitoring())
