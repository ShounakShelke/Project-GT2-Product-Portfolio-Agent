# config.py

**Path:** `config\config.py`

## Imports
- `os`

## Classes

## Functions

## Source Code
```python
import os

# Database Settings
SQLITE_DB_PATH = os.getenv("SQLITE_DB_PATH", "company_products.db")
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")

# File Paths
JSON_MASTER_FILE = os.getenv("JSON_MASTER_FILE", "Company_Product_Details_KG.json")

# Crawler Settings
TIER_1_SOURCES = [
    "tatamotors.com",
    "ashokleyland.com",
    "mahindra.com",
    "eichermotors.com",
    "bharatbenz.com"
]

TIER_2_SOURCES = [
    "trucksdekho.com",
    "91trucks.com",
    "truckjunction.com",
    "commercialvehicle.in",
    "autocarpro.in"
]

TIER_3_SOURCES = [
    "business-standard.com",
    "wikipedia.org",
    "bloomberg.com",
    "crunchbase.com",
    "statista.com"
]

# Scheduler Settings (in hours)
SCHEDULE_DAILY = 24
SCHEDULE_WEEKLY = 168
SCHEDULE_MONTHLY = 720

```
