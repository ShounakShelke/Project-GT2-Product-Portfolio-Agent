import os
from app.logger import get_logger

logger = get_logger(__name__)

class QueryRouter:
    def __init__(self, json_kg, sqlite, neo4j, vector):
        self.json_kg = json_kg
        self.sqlite = sqlite
        self.neo4j = neo4j
        self.vector = vector

    def route(self, intent, entities):
        logger.info(f"Routing intent: {intent} with entities: {entities}")
        
        # 1. Handle Bypass for General Questions
        if intent == "general_question":
            return None, False # Let LLM handle it, but don't bypass LLM

        # 2. Define Routing Groups
        # Technical Group: Needs precise specs
        technical_intents = [
            "specification_query", "variant_query", "feature_query", 
            "technology_query", "payload_query", "battery_query"
        ]
        
        # Portfolio Group: Needs structural/hierarchical data
        portfolio_intents = [
            "portfolio_query", "oem_information", "vehicle_information", 
            "sustainability_query", "variant_query"
        ]
        
        # Comparison Group: Needs data for multiple entities
        comparison_intents = [
            "product_comparison", "recommendation_query", 
            "similar_vehicle_query", "fleet_query"
        ]
        
        # Market/Research Group: Needs broad context
        research_intents = [
            "market_information", "deep_research_query", "application_query"
        ]

        results = {}
        
        # Extract key entities for retrieval
        oems = entities.get("OEM", [])
        vehicles = entities.get("Vehicle", [])
        
        # --- RETRIEVAL LOGIC ---
        
        # A. Technical Retrieval (SQLite + KG)
        if intent in technical_intents or intent in comparison_intents:
            for vehicle in vehicles:
                spec_data = self.sqlite.get_vehicle_specs(vehicle)
                if spec_data:
                    results[f"sqlite_{vehicle}"] = spec_data
        
        # B. Portfolio/Structural Retrieval (JSON KG + Neo4j)
        if intent in portfolio_intents or intent in comparison_intents or intent in research_intents:
            for oem in oems:
                kg_data = self.json_kg.get_oem_portfolio(oem)
                if kg_data:
                    results[f"kg_{oem}"] = kg_data
                
                neo_data = self.neo4j.get_oem_relationships(oem)
                if neo_data:
                    results[f"neo4j_{oem}"] = neo_data

        # C. Vector Search (for semantic/application queries)
        if intent in research_intents or intent == "application_query":
            # Use the original query for vector search
            # Note: In a real scenario, we'd pass the query string here
            # Since route() doesn't have the query, we rely on the pipeline to handle 
            # the actual vector search or we'd need to pass the query to route().
            # For now, we mark it as a potential hit if entities are present.
            pass

        # 3. Determine if we can bypass LLM (Direct Answer)
        # We only bypass if it's a very simple spec query and we found the exact match
        bypass_llm = False
        if intent == "specification_query" and len(vehicles) == 1:
            vehicle = vehicles[0]
            if f"sqlite_{vehicle}" in results:
                # Return the raw spec as a string for direct answer
                return results[f"sqlite_{vehicle}"], True

        return results, bypass_llm