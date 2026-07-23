# README.md

**Path:** `archive\Agent Chatbot\chatbot_module_v2\README.md`

# Chatbot Module V2

This module provides the backend for the AI Product Portfolio Agent, utilizing a robust parallel multi-agent architecture and resilient database fallback.

## Setup

1. Copy `.env.example` to `.env` and fill in credentials.
2. Install requirements: `pip install -r requirements.txt`
3. Run: `python app/main.py`
4. Test Queries: `python test_queries.py`

## Architecture
See `docs/architecture.md` and `docs/data_flow.md`.

## Features
- **Fallback Database Modes:** Automatically falls back from Neo4j/SQLite to JSON-only mode. No crashes.
- **Parallel Agents:** Uses a Multi-Agent RAG pipeline (Retrieval, KG, Research, Validation, Portfolio, Formatter) with multiple data sources.
- **Custom Logging:** Single-line output with suppressed stack traces for clean terminal execution.

## Testing & Demos
Refer to `DEMO.md` for a demonstration of query processing and `docs/database_modes.md` for our 5 operational modes. We also provide `test_queries.py` to trigger the Orchestrator with different types of user intents.
