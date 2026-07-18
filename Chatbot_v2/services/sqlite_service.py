import sqlite3
from app.logger import get_logger

logger = get_logger(__name__)

class SQLiteService:
    def __init__(self, db_path="data/company_products.db"):
        self.db_path = db_path
        self.enabled = True
        self._test_connection()

    def _test_connection(self):
        try:
            conn = sqlite3.connect(self.db_path)
            conn.close()
            logger.info("SQLite connection successful.")
        except Exception as e:
            logger.warning("SQLite unavailable. Falling back to JSON mode.", exc_info=True)
            self.enabled = False

    def search(self, query):
        if not self.enabled:
            return []
        # Mock search implementation
        return []

    def get_vehicle_specs(self, vehicle: str):
        if not self.enabled:
            return None
        # Return mock or perform real sqlite query
        return None

    def update(self, data):
        if not self.enabled:
            return False
        # Mock update
        return True
