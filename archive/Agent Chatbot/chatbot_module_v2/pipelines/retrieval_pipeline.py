from app.logger import get_logger
from agents.research_agent import ResearchAgent
from agents.kg_agent import KGAgent
from agents.retrieval_agent import RetrievalAgent
from services.crawler_service import CrawlerService
from services.scraper_service import ScraperService
from services.json_kg_service import JsonKnowledgeGraphService
from services.neo4j_service import Neo4jService
from services.vector_service import VectorService
from services.sqlite_service import SQLiteService

logger = get_logger(__name__)

class RetrievalPipeline:
    def __init__(self):
        # Initialize services
        self.crawler_service = CrawlerService()
        self.scraper_service = ScraperService()
        self.json_kg_service = JsonKnowledgeGraphService()
        self.neo4j_service = Neo4jService()
        self.vector_service = VectorService()
        self.sqlite_service = SQLiteService()
        
        # Initialize agents
        self.research_agent = ResearchAgent(self.crawler_service, self.scraper_service)
        self.kg_agent = KGAgent(self.json_kg_service, self.neo4j_service)
        self.retrieval_agent = RetrievalAgent(self.vector_service, self.sqlite_service)

    def execute(self, plan):
        logger.info("Executing parallel retrieval pipeline")
        
        kg_results = self.kg_agent.query_kg(plan)
        retrieval_results = self.retrieval_agent.retrieve(plan)
        
        # Determine if information is missing and web research is needed
        # (Mock logic: always do a quick crawl if it's missing something)
        # Actually in the plan it says: memory -> json -> vector -> sqlite -> neo4j -> web
        # Since the architecture says parallel agents, we run them all but they respect fallback.
        
        research_results = self.research_agent.research(plan)
        
        # Context Aggregator Step
        aggregated_context = {
            "kg": kg_results,
            "retrieval": retrieval_results,
            "research": research_results
        }
        
        return aggregated_context
