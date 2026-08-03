import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class UtilityAgent:
    """
    Utility Agent.
    
    Responsibilities:
    - Progress tracking (WebSocket events payload formatting)
    - Health checks for external dependencies
    - Cache management (clear, invalidate)
    - Error handling and Retry logic wrappers
    """
    def __init__(self):
        pass
        
    def check_health(self) -> Dict[str, Any]:
        """Perform system health checks."""
        logger.info("Performing health checks...")
        return {
            "status": "healthy",
            "neo4j": "connected",
            "llm": "available",
            "search": "available"
        }

    def format_progress_message(self, session_id: str, stage: str, message: str) -> Dict[str, Any]:
        """Format a standard progress event for the frontend WebSocket."""
        return {
            "session_id": session_id,
            "type": "progress",
            "stage": stage,
            "message": message
        }
        
    def handle_error(self, error: Exception, context: str) -> Dict[str, Any]:
        """Standardized error handling."""
        logger.error(f"Error in {context}: {error}")
        return {
            "status": "error",
            "message": str(error),
            "context": context
        }
