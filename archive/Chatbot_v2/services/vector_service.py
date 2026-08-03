from app.logger import get_logger

logger = get_logger(__name__)


class VectorService:
    def __init__(self):
        self.enabled = True

    def search(self, query):
        if not self.enabled:
            return []
        logger.info(f"Searching Vector DB for: {query}")
        # Mock search
        return []

    def update(self, data):
        if not self.enabled:
            return False
        # Mock update
        return True
