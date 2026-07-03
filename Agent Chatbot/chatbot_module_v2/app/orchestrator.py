from app.logger import get_logger
from pipelines.rag_pipeline import RAGPipeline

logger = get_logger(__name__)

class AgentOrchestrator:
    def __init__(self):
        self.rag_pipeline = RAGPipeline()
        
    def process_query(self, query: str) -> str:
        logger.info(f"Orchestrator received query: {query}")
        try:
            response = self.rag_pipeline.generate_response(query)
            return response
        except Exception as e:
            logger.error("Error processing query", exc_info=True)
            return "I apologize, but I encountered an error processing your query."
