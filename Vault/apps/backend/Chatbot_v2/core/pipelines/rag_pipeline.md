# rag_pipeline.py

**Path:** `apps\backend\Chatbot_v2\core\pipelines\rag_pipeline.py`

## Imports
- `time`
- `backend.Chatbot_v2.app.logger`
- `backend.Chatbot_v2.services.intent_classifier`
- `backend.Chatbot_v2.services.entity_extractor`
- `backend.Chatbot_v2.services.query_router`
- `backend.Chatbot_v2.services.json_kg_service`
- `backend.Chatbot_v2.services.sqlite_service`
- `backend.Chatbot_v2.services.neo4j_service`
- `backend.Chatbot_v2.services.vector_service`
- `backend.Chatbot_v2.services.crawler_service`
- `backend.Chatbot_v2.agents.formatter_agent`
- `backend.Chatbot_v2.services.llm_manager`

## Classes
- `RAGPipeline`

## Functions
- `__init__`
- `generate_response`
- `_determine_execution_mode`
- `_get_mode_parameters`
- `_print_diagnostics`

## Source Code
```python
import time
from backend.Chatbot_v2.app.logger import get_logger
from backend.Chatbot_v2.services.intent_classifier import IntentClassifier
from backend.Chatbot_v2.services.entity_extractor import EntityExtractor
from backend.Chatbot_v2.services.query_router import QueryRouter
from backend.Chatbot_v2.services.json_kg_service import JsonKnowledgeGraphService
from backend.Chatbot_v2.services.sqlite_service import SQLiteService
from backend.Chatbot_v2.services.neo4j_service import Neo4jService
from backend.Chatbot_v2.services.vector_service import VectorService
from backend.Chatbot_v2.services.crawler_service import CrawlerService
from backend.Chatbot_v2.agents.formatter_agent import FormatterAgent
from backend.Chatbot_v2.services.llm_manager import LLMManager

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

    def generate_response(
        self, query: str, model_version: str = "Portfolio_V1", max_thinking: bool = False
    ):
        start_time = time.time()

        # Determine execution mode based on model_version and max_thinking
        mode = self._determine_execution_mode(model_version, max_thinking)
        logger.info(f"Executing query in mode: {mode}")

        # 1. Intent & Entity Extraction
        intent = self.intent_classifier.classify(query)
        entities = self.entity_extractor.extract_entities(query)

        # 2. Routing & Retrieval with mode-specific configuration
        routed_result, bypass_llm = self.router.route(intent, entities, mode)

        # 3. Web Research Fallback (if not bypassed and context is thin)
        web_data = None
        web_status = "Disabled"
        if not bypass_llm:
            # Trigger web research if intent is portfolio or unknown and local data is minimal
            if intent in ["portfolio_query", "unknown"] or not routed_result:
                web_status = "Enabled"
                web_data = self.crawler.crawl_web(query)

        # 4. Final Answer Generation with mode-specific parameters
        if bypass_llm:
            final_answer = routed_result
        else:
            # Prepare data for formatter
            processed_data = {
                "kg": routed_result if isinstance(routed_result, dict) else {},
                "retrieval": routed_result if isinstance(routed_result, dict) else {},
                "research": {"web": web_data} if web_data else {},
                "web_crawled_data": web_data if web_data else [],
                "mode": mode,
            }

            # Apply mode-specific parameters
            temperature, max_tokens = self._get_mode_parameters(mode)

            final_answer = self.formatter.format_report(processed_data, intent, query)

        elapsed_time = time.time() - start_time

        # 5. Cleaned Professional Terminal UI
        self._print_diagnostics(query, intent, entities, web_status, elapsed_time)

        return final_answer

    def _determine_execution_mode(self, model_version: str, max_thinking: bool) -> str:
        """Determine execution mode based on model version and max_thinking flag."""
        if model_version == "Portfolio_V2" and max_thinking:
            return "Portfolio_V2_MaxThinking"
        elif model_version == "Portfolio_V2":
            return "Portfolio_V2"
        elif max_thinking:
            return "Portfolio_V1_MaxThinking"
        else:
            return "Portfolio_V1"

    def _get_mode_parameters(self, mode: str) -> tuple[float, int]:
        """Get temperature and max_tokens based on execution mode."""
        if mode == "Portfolio_V2_MaxThinking":
            return 0.7, 3000
        elif mode == "Portfolio_V2":
            return 0.3, 1500
        elif mode == "Portfolio_V1_MaxThinking":
            return 0.5, 2000
        else:  # Portfolio_V1
            return 0.1, 1000

    def _print_diagnostics(self, query, intent, entities, web_status, elapsed):
        # Format entities for display
        entity_str = "\n".join([f"{k:12} : {', '.join(v)}" for k, v in entities.items() if v])
        if not entity_str:
            entity_str = "None"

        print("\n" + "=" * 40)
        print("[Query]")
        print(f"{query}\n")
        print("[Intent]")
        print(f"{intent}\n")
        print("[Entities]")
        print(f"{entity_str}\n")
        print("[Time]")
        print(f"{elapsed:.2f}s")
        print("=" * 40)

```
