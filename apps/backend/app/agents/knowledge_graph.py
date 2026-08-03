import logging
from typing import Dict, Any, List

from app.knowledge.schema import enforce_schema
from app.services.sync_service import SyncOrchestrator

logger = logging.getLogger(__name__)

class KnowledgeGraphAgent:
    """
    Knowledge Graph Agent.
    
    Responsibilities:
    - Schema enforcement (Neo4j)
    - Weekly update orchestration
    - Incremental upserts
    - Conflict/duplicate detection
    - JSON sync
    - Rollback support
    """
    def __init__(self, neo4j_driver, sync_orchestrator: SyncOrchestrator):
        self.driver = neo4j_driver
        self.sync_orchestrator = sync_orchestrator

    async def initialize_schema(self):
        """Enforce the Neo4j schema on startup."""
        logger.info("Enforcing Neo4j schema constraints and indexes.")
        await enforce_schema(self.driver)
        
    async def run_weekly_update(self, source_data: List[Dict[str, Any]]):
        """Trigger the weekly update process manually or via scheduler."""
        logger.info("Knowledge Graph Agent triggering weekly update...")
        result = await self.sync_orchestrator.run_weekly_sync(source_data)
        
        # Additional logic for rollback or conflict resolution reporting can be handled here.
        if result.get("error", 0) > 0:
            logger.warning("Errors occurred during weekly sync. Manual intervention may be required.")
            
        return result
