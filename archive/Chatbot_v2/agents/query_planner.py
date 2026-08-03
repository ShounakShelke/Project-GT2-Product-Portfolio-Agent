from app.logger import get_logger

logger = get_logger(__name__)


class QueryPlanner:
    def __init__(self):
        pass

    def plan(self, query):
        logger.info(f"Planning strategy for query: {query}")
        return {
            "query": query,
            "intents": ["informational"],
            "targets": ["json", "vector", "sqlite", "neo4j", "web"],
        }
