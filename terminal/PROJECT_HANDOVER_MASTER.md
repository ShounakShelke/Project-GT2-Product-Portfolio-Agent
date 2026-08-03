# 📦 Project Handover Master: Deep Research Product Portfolio Intelligence Platform (v1.5)

## 📌 Introduction
This document provides all the necessary technical information for a software engineer to take over the development, maintenance, and scaling of the Product Portfolio Intelligence Platform.

---

## 🏗️ System Architecture Overview
The platform is an **Agentic RAG** system. It does not rely on a single LLM prompt but uses a pipeline of specialized agents:
`User Query` $\rightarrow$ `Intent Classifier` $\rightarrow$ `Entity Extractor` $\rightarrow$ `Query Router` $\rightarrow$ `Multi-DB Retrieval` $\rightarrow$ `Deep Research (Optional)` $\rightarrow$ `Formatter Agent` $\rightarrow$ `Final Report`.

### Core Tech Stack
- **Language**: Python 3.10+
- **LLMs**: Gemini 1.5 Flash (Primary), Gemma-4 (Secondary), Llama 3.3 (Tertiary).
- **Databases**: 
    - **JSON KG**: Product hierarchy.
    - **Neo4j**: Relationship mapping.
    - **SQLite**: Technical specifications.
    - **Vector DB**: Semantic search.

---

## 📂 Folder Structure & Key Files
```text
chatbot_module/
├── agents/              # Logic for Intent, Entity, and Formatting agents.
├── app/                 # main.py (Entry point) and orchestrator.
├── pipelines/           # rag_pipeline.py (The core execution flow).
├── services/            # DB connectors (sqlite_service, neo4j_service, etc.) and LLMManager.
├── data/                # Local storage for JSON KG and SQLite DB.
└── scripts/             # populate_kb.py (The master data ingestion script).
```

---

## 🛠️ Operational Guide

### 1. How to Run the Project
1. Install dependencies: `pip install -r chatbot_module/requirements.txt`.
2. Configure `.env` in `chatbot_module/` with API keys for LLMs and Neo4j credentials.
3. Run the application: `python chatbot_module/app/main.py`.

### 2. How to Add a New OEM
To add a new OEM (e.g., "Volvo Trucks") to the system:
1. **Update JSON KG**: Add the OEM and its product hierarchy to `Company_Product_Details_KG.json`.
2. **Update SQLite**: Insert technical specifications into the `Specifications` table.
3. **Update Neo4j**: Create the `OEM` node and `MANUFACTURES` edges to vehicles.
4. **Run Sync**: Use `python chatbot_module/scripts/populate_kb.py` to ensure all DBs are synchronized.

### 3. How to Add a New LLM Provider
1. Open `chatbot_module/services/llm_manager.py`.
2. Create a new class inheriting from `LLMProvider`.
3. Implement the `generate_response` method.
4. Add the provider type to the `_get_provider` factory method.
5. Update `.env` with the new provider's details.

### 4. How to Debug the Pipeline
- **Intent Issues**: Check `chatbot_module/services/intent_classifier.py` and the system prompt.
- **Retrieval Gaps**: Check `chatbot_module/services/query_router.py` to see if the intent is hitting the correct DB.
- **Formatting Issues**: Modify the templates in `chatbot_module/agents/formatter_agent.py`.

---

## ⚠️ Known Issues & Troubleshooting
- **Neo4j Connection**: Ensure the Neo4j Desktop/Server is running and the password matches `.env`.
- **API Quotas**: If Gemini fails, the system automatically switches to Nvidia/Groq. Check logs for `Provider failed` warnings.
- **Data Drift**: If the LLM provides outdated info, trigger the `CrawlerService` to refresh the local KG.

---

## 🗺️ Roadmap for Future Development
1. **Trust Scoring**: Implement a system to rank web sources by authority.
2. **Incremental Crawling**: Automate the `populate_kb.py` to run weekly.
3. **User Feedback Loop**: Allow users to "Correct" a fact, which then updates the SQLite DB.
4. **Multi-Modal Support**: Integrate image retrieval for vehicle models.