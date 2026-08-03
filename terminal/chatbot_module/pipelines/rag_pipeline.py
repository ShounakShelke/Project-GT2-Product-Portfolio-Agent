import time
import json
from app.logger import get_logger
from services.intent_classifier import IntentClassifier
from services.entity_extractor import EntityExtractor
from services.query_router import QueryRouter
from services.json_kg_service import JsonKnowledgeGraphService
from services.sqlite_service import SQLiteService
from services.neo4j_service import Neo4jService
from services.vector_service import VectorService
from services.crawler_service import CrawlerService
from agents.formatter_agent import FormatterAgent
from services.llm_manager import LLMManager

logger = get_logger(__name__)

class RAGPipeline:
    def __init__(self):
        # Initialize Services
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        self.json_kg = JsonKnowledgeGraphService()
        self.sqlite = SQLiteService()
        self.neo4j = Neo4jService()
        self.vector = VectorService()
        self.crawler = CrawlerService()
        self.llm_manager = LLMManager()
        
        self.router = QueryRouter(self.json_kg, self.sqlite, self.neo4j, self.vector)
        self.formatter = FormatterAgent()

    def run(self, query: str):
        start_time = time.time()
        
        # 1. Intent & Entity Extraction
        intent = self.intent_classifier.classify(query)
        entities = self.entity_extractor.extract_entities(query)
        
        # 2. Routing & Retrieval
        routed_result, bypass_llm = self.router.route(intent, entities)
        
        # 3. Web Research Fallback (if not bypassed and context is thin)
        web_data = None
        web_status = "Disabled"
        if not bypass_llm:
            # Trigger web research if intent is portfolio or unknown and local data is minimal
            if intent in ["portfolio_query", "unknown"] or not routed_result:
                web_status = "Enabled"
                web_data = self.crawler.crawl_web(query)
        
        # 4. Final Answer Generation
        if bypass_llm:
            final_answer = routed_result
        else:
            # Prepare data for formatter
            processed_data = {
                "kg": routed_result if isinstance(routed_result, dict) else {},
                "retrieval": routed_result if isinstance(routed_result, dict) else {},
                "research": {"web": web_data} if web_data else {},
                "web_crawled_data": web_data if web_data else []
            }
            final_answer = self.formatter.format_report(processed_data, intent, query)

        elapsed_time = time.time() - start_time
        
        # 5. Cleaned Professional Terminal UI
        self._print_diagnostics(query, intent, entities, web_status, elapsed_time)
        
        return final_answer

    def _print_diagnostics(self, query, intent, entities, web_status, elapsed):
        # Format entities for display
        entity_str = "\n".join([f"{k:12} : {', '.join(v)}" for k, v in entities.items() if v])
        if not entity_str: entity_str = "None"
        
        print("\n" + "━"*40)
        print("🔍 Query")
        print(f"{query}\n")
        
        print("🧠 Intent")
        print(f"{intent}\n")
        
        print("🏷️ Entities")
        print(f"{entity_str}\n")
        
        print("🌐 Research")
        print(f"Web Search : {web_status}\n")
        
        print("⏱ Time")
        print(f"{elapsed:.2f}s")
        print("━"*40)