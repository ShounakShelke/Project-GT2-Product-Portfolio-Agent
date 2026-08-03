import asyncio
import sys
import os

# Add apps/backend to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.agents.orchestrator import QueryRouter
from app.schemas.enums import QueryType

QUERIES = [
    "What is the payload capacity of Tata Ace Gold?",
    "Compare Tata Intra V50 with Mahindra Jeeto",
    "Which is better for FMCG delivery in city?",
    "Show me 12-wheeler trucks from Tata Motors",
    "What is the price of Signa 5530.S?",
    "List all electric trucks by Tata",
    "How does Ashok Leyland Bada Dost compare to Tata Intra?",
    "I need a tipper for mining operations with 20T payload",
    "What is the GVW of Prima 2830.K?",
    "Show me the specifications for Tata Magic Express",
    "Which Tata truck is best for long haul?",
    "Find commercial vehicles with CNG fuel type",
    "I'm looking for a 6-wheeler truck for agriculture",
    "What is the battery capacity of Tata Ace EV?",
    "Compare range of Tata Ace EV and Mahindra Treo Zor",
    "Show me vehicles for e-commerce delivery",
    "Are there any upcoming electric trucks from Tata?",
    "What is the price of Tata LPT 1918?",
    "Show me light commercial vehicles from Tata",
    "Which truck has the best mileage in 10-15 tonne category?",
    "Compare Tata Winger Cargo and Force Urbania",
    "I want to buy a fleet of 5 trucks for construction",
    "What is the warranty on Tata Signa trucks?",
    "Are there any discounts on Tata Yodha?",
    "What is the payload of Tata Intra V30?",
    "Show me trucks with sleeper cabin",
    "Which vehicle is suitable for a food truck business?",
    "Compare Tata Ultra T.7 and Eicher Pro 2049",
    "What are the financing options for Tata commercial vehicles?",
    "Find trucks with a GVW greater than 40000 kg",
]

def run_tests():
    router = QueryRouter()
    print(f"{'Query':<60} | {'Detected Intent':<20} | {'Facets'}")
    print("-" * 120)
    for q in QUERIES:
        plan = router.classify(q)
        facets = ", ".join(plan.intent_facets) if plan.intent_facets else ""
        print(f"{q:<60} | {plan.query_type.value:<20} | {facets}")

if __name__ == "__main__":
    run_tests()
