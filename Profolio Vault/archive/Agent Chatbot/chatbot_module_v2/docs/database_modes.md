# database_modes.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\docs\database_modes.md`

# Database Fallback Modes

The chatbot supports 5 operation modes based on availability:

1. **Mode 1: JSON only.** (Default)
2. **Mode 2: JSON + SQLite.**
3. **Mode 3: JSON + Neo4j.**
4. **Mode 4: JSON + SQLite + Neo4j.**
5. **Mode 5: Full system.** (Includes Web Crawling/Scraping)

If SQLite or Neo4j are unavailable, the services catch the connection errors, log a `[WARNING]` single-line message, set their `enabled` flag to `False`, and continue operation. The system never crashes due to database absence.
