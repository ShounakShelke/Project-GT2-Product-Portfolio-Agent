# config.py

**Path:** `apps\backend\crawler\config.py`

## Imports
- `os`

## Classes

## Functions

## Source Code
```python
import os

# Database Settings
SQLITE_DB_PATH = os.getenv(
    "SQLITE_DB_PATH", os.path.join(os.path.dirname(__file__), "..", "data", "company_products.db")
)
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# LLM Settings
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")  # "gemini" or "openai"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# File Paths
JSON_MASTER_FILE = os.getenv(
    "JSON_MASTER_FILE",
    os.path.join(
        os.path.dirname(__file__), "..", "data", "sources", "Company_Product_Details_KG.json"
    ),
)

# Crawler Settings
TIER_1_SOURCES = [
    "tatamotors.com",
    "ashokleyland.com",
    "mahindra.com",
    "eichermotors.com",
    "bharatbenz.com",
    "altigreen.com",
    "arrival.com",
]

TIER_2_SOURCES = [
    "trucksdekho.com",
    "91trucks.com",
    "truckjunction.com",
    "commercialvehicle.in",
    "autocarpro.in",
]

# Scheduler Settings (in hours)
SCHEDULE_DAILY = 24
SCHEDULE_WEEKLY = 168
SCHEDULE_MONTHLY = 720

```
