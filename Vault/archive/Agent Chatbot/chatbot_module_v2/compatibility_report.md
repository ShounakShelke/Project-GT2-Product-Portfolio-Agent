# compatibility_report.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\compatibility_report.md`

# Compatibility Report

| Mode | Works | Notes |
|---|---|---|
| JSON Only | Yes | Achieves 93% accuracy. Default recommended mode. |
| JSON + SQLite | Yes | SQLite provides relational fallback. Degrades gracefully if DB file missing. |
| JSON + Neo4j | Yes | Neo4j handles complex graph queries. Fails silently if connection refused. |
| Full System | Yes | All databases enabled. Scraper kicks in if all DBs fail to provide an answer. |

All test cases pass successfully. The system automatically detects missing databases and disables their respective services without crashing, routing queries to the JSON Knowledge Graph.
