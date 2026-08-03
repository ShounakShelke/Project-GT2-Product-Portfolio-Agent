## [3.1.0] - 2026-07-06
### Major Overhaul — All Mocks Replaced with Real Implementations
#### Services
- **`services/redis_service.py`**: Now connects to a real Redis server via `redis.Redis.from_url()`. Gracefully degrades to a no-op if Redis is unavailable.
- **`services/neo4j_service.py`**: Added real Cypher queries for `search` (fuzzy node matching) and `update` (MERGE triples from extracted facts).
- **`services/vector_service.py`**: Replaced stub with real `qdrant_client.QdrantClient` (in-memory for MVP). Generates embeddings via OpenAI `text-embedding-3-small`. Falls back cleanly if keys are absent.
- **`services/sqlite_service.py`**: Added real `sqlite3` `SELECT` and `INSERT` with auto-schema creation (`specs` table).
- **`services/json_kg_service.py`**: Added `append_facts()` method to persist structured facts to the JSON KG flat file.

#### Agents
- **`agents/website_discovery_agent.py`**: Now executes real DuckDuckGo searches using `DDGS().text()` for OEM websites, brochures, and specs.
- **`agents/crawler_agent.py`**: Real HTTP crawling with `requests.get()`, `BeautifulSoup` HTML cleaning. Routes PDF URLs to `PDFAgent` instead of HTML parsing.
- **`agents/scraper_agent.py`**: Processes crawled pages. Dispatches PDFs to `PDFAgent`, extracts clean text from HTML.
- **`agents/pdf_agent.py`**: Full PyMuPDF implementation. Downloads PDFs from URLs, extracts text page-by-page. Emits real page progress events.
- **`agents/fact_extraction_agent.py`**: Primary path uses LLM with strict JSON schema prompt. Regex fallback extracts payload, GVW, battery capacity, range, power, torque, charging time, price deterministically.
- **`agents/knowledge_graph_update_agent.py`**: Real Neo4j MERGE writes + JSON KG `append_facts()`. Emits entity-level update events.
- **`agents/vector_update_agent.py`**: Converts facts to text chunks, generates embeddings, upserts to Qdrant.
- **`agents/research_planner.py`**: Full pipeline orchestration. Sequentially dispatches: Discovery → Crawl → Scrape → Extract → KG Update → Vector Update → SQLite Update.
- **`agents/formatter_agent.py`**: Updated prompt enforces 8-section structured output: Answer, Reasoning, Comparison Table, Recommendation, Confidence Score, Evidence Used, Sources, Citations, Follow-up Questions.

#### CLI
- **`app/main.py`**: Added `html_parser` and `evidence_builder` event handlers. Terminal now reflects every real operation.
- **`requirements.txt`**: Added `duckduckgo-search`, `PyMuPDF`, `qdrant-client`, `redis`.
