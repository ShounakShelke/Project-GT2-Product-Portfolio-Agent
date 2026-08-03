import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from app.services.sync_service import SyncOrchestrator
from app.knowledge.sync_service import KnowledgeSyncService

logger = logging.getLogger(__name__)

async def weekly_update_job():
    logger.info("Running weekly update job")
    
    mock_source_data = [
        {"type": "OEM", "data": {"id": "tata_motors", "name": "Tata Motors"}, "source": "oem_api"},
        {"type": "OEM", "data": {"id": "mahindra", "name": "Mahindra"}, "source": "oem_api"}
    ]
    
    knowledge_sync = KnowledgeSyncService()
    orchestrator = SyncOrchestrator(knowledge_sync)
    
    result = await orchestrator.run_weekly_sync(mock_source_data)
    logger.info(f"Weekly update job finished with result: {result}")

def setup_weekly_tasks():
    scheduler = AsyncIOScheduler()
    scheduler.add_job(weekly_update_job, 'cron', day_of_week='sun', hour=2, minute=0)
    scheduler.start()
    logger.info("Weekly update scheduler started")
