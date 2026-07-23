# rag_pipeline.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\pipelines\rag_pipeline.py`

## Imports
- `app.logger`
- `services.intent_classifier`
- `services.entity_extractor`
- `services.query_router`
- `services.json_kg_service`
- `services.sqlite_service`
- `services.neo4j_service`
- `services.vector_service`
- `services.crawler_service`
- `agents.validation_agent`
- `agents.portfolio_agent`
- `agents.formatter_agent`

## Classes
- `RAGPipeline`

## Functions
- `__init__`
- `generate_response`

## Source Code
```python
from app.logger import get_logger
from services.intent_classifier import IntentClassifier
from services.entity_extractor import EntityExtractor
from services.query_router import QueryRouter
from services.json_kg_service import JsonKnowledgeGraphService
from services.sqlite_service import SQLiteService
from services.neo4j_service import Neo4jService
from services.vector_service import VectorService
from services.crawler_service import CrawlerService
from agents.validation_agent import ValidationAgent
from agents.portfolio_agent import PortfolioAgent
from agents.formatter_agent import FormatterAgent

logger = get_logger(__name__)

class RAGPipeline:
    def __init__(self):
        self.memory_cache = {}
        
        # Initialize new services
        self.intent_classifier = IntentClassifier()
        self.entity_extractor = EntityExtractor()
        
        # Initialize storage services
        self.json_kg = JsonKnowledgeGraphService()
        self.sqlite = SQLiteService()
        self.neo4j = Neo4jService()
        self.vector = VectorService()
        self.crawler = CrawlerService()
        
        self.query_router = QueryRouter(self.json_kg, self.sqlite, self.neo4j, self.vector)
        
        # Keep necessary agents for LLM formatting/validation
        self.validator = ValidationAgent()
        self.portfolio = PortfolioAgent()
        self.formatter = FormatterAgent()

    def generate_response(self, query: str) -> str:
        # Step 1: Memory Cache
        if query in self.memory_cache:
            logger.info("Answer found in memory cache.")
            return self.memory_cache[query]

        # Step 2: Intent Classification
        intent = self.intent_classifier.classify(query)
        logger.info(f"Detected Intent: {intent}")

        # Step 3: Entity Extraction
        entities = self.entity_extractor.extract_entities(query)
        logger.info(f"Extracted Entities: {entities}")

        # Step 4: Query Routing & Execution
        route_result, bypass_llm = self.query_router.route(intent, entities)

        # Step 5: Check if bypass LLM
        if bypass_llm:
            logger.info("Bypassing LLM generation.")
            self.memory_cache[query] = route_result
            return route_result

        # Check for empty context
        if not route_result or all(not v for v in route_result.values() if isinstance(v, (list, dict))):
            logger.info(f"Empty context found for intent '{intent}'. Triggering web search crawler...")
            crawled_data = self.crawler.crawl_web(query)
            
            # Store crawled data in our databases for future use
            logger.info("Storing crawled data into knowledge bases...")
            self.neo4j.update(crawled_data)
            self.sqlite.update(crawled_data)
            self.json_kg.update("products", crawled_data[0] if isinstance(crawled_data, list) else crawled_data)
            
            # Just passing it to route_result for downstream agent processing
            route_result = {"web_crawled_data": crawled_data}

        # Step 6: Validation
        validated_data = self.validator.validate(route_result)
        
        # Step 7: Reasoning Engine & Portfolio Agent
        processed_data = self.portfolio.process(validated_data)
        
        # Step 8: LLM Formatter (Strictly for natural language, NOT retrieval)
        final_response = self.formatter.format_report(processed_data)
        
        # Update memory cache
        self.memory_cache[query] = final_response
        
        return final_response

```
