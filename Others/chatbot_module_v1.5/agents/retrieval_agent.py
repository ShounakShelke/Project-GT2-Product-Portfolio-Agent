from app.logger import get_logger

logger = get_logger(__name__)

class RetrievalAgent:
    def __init__(self, vector_service, sqlite_service):
        self.vector_service = vector_service
        self.sqlite_service = sqlite_service

    def retrieve(self, plan):
        logger.info("Executing Retrieval Agent strategy")
        query = plan.get("query")
        
        vector_results = self.vector_service.search(query)
        sqlite_results = self.sqlite_service.search(query)
        
        return {
            "vector": vector_results,
            "sqlite": sqlite_results
        }
