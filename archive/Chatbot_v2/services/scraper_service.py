from app.logger import get_logger

logger = get_logger(__name__)


class ScraperService:
    def __init__(self):
        pass

    def scrape_brochure(self, url):
        logger.info(f"Scraping brochure from: {url}")
        # Mock scrape
        return {}

    def search_external_api(self, query):
        logger.info(f"Searching external API for: {query}")
        # Mock search
        return {}
