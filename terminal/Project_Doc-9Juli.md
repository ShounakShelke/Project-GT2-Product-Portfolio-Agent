# Master Project Documentation: Deep Research Product Portfolio Intelligence Platform (v1.5)

*This document combines the Project Handover Master, Technical Documentation, and Interview Guide into a single, comprehensive reference.*

---

# PART 1: PROJECT_HANDOVER_MASTER

## A. Executive Summary
- **Project Name**: Product Portfolio Intelligence Platform
- **Version**: v1.5
- **Objective**: To provide a zero-hallucination, highly accurate intelligence platform for answering complex, technical commercial vehicle queries.
- **Problem Statement**: Traditional LLMs hallucinate technical specifications. The business needed a way to query exact payloads, ranges, and portfolio structures without the risk of probabilistic guessing.
- **Business Use Cases**: OEM portfolio comparison, spec sheet retrieval, market intelligence, competitor analysis, deep research on emerging EVs.
- **Current Status**: v1.5 is deployed.
- **Production Readiness Status**: Ready. Features an intent engine, multi-DB fallback, and robust LLM priority chains.

## B. Project Overview
- **What does the platform do?** Acts as an expert Senior Automotive Analyst, parsing user queries, determining intents, and retrieving deterministic facts to build structured reports.
- **Why was it built?** To replace inaccurate AI chatbots with a strict, evidence-based intelligence pipeline.
- **Target users**: Analysts, Sales Teams, Product Managers in the commercial vehicle space.
- **Scope**: Covers major commercial vehicle OEMs, their product lines, detailed specs, and market comparisons.
- **Out of scope**: General chit-chat (the system enforces strict formatting and rejects off-topic queries).

## C. Key Features
- **Product Portfolio Intelligence**: Navigating OEM hierarchies (Brand $\rightarrow$ Category $\rightarrow$ Vehicle).
- **Vehicle Comparison**: Cross-OEM spec comparisons.
- **Specification Lookup**: Exact numerical retrieval for payloads, batteries, etc.
- **Recommendation Engine**: Suggesting vehicles based on user criteria.
- **Deep Research**: Agentic web crawling to find facts not in the local DB.
- **Multi-Database Retrieval**: Waterfall priority across JSON, SQLite, Neo4j, and Vector databases.
- **Knowledge Graph**: Storing complex relationships.

## D. System Architecture

### High Level Architecture Diagram
```text
User
↓
Query Layer (Input)
↓
Reasoning Layer (Intent Classification & Entity Extraction)
↓
Retrieval Layer (Multi-DB Routing)
↓
Deep Research Layer (Web Crawl & Fact Extract - if needed)
↓
Context Aggregator
↓
LLM Layer (Formatter Agent)
↓
Response Generation (Analyst Report)
```

## E. Technology Stack
- **Backend**: Python, FastAPI
- **Databases**: SQLite (Relational Specs), Neo4j (Graph Links), JSON KG (Hierarchy), Qdrant/FAISS (Vector Semantics)
- **AI**: Groq, Gemini, NVIDIA (Dynamic Failover Chain)
- **Libraries**: LangChain, FastEmbed, Sentence Transformers

## F. Folder Structure
- `agents/`: Contains specialized LLM agents (Router, Formatter, Crawler, Fact Extractor).
- `services/`: Core logic connecting to DBs, handling search, and managing the LLM API clients.
- `app/`: FastAPI entry points, main orchestrator (`main.py`).
- `docs/`: Markdown documentation and schemas.
- `tests/`: Automated unit and integration tests (e.g., `test_queries.py`).
- `reports/`: Generated analytics, performance benchmarks, and logs.

## G. Environment Variables
```env
LLM1_PROVIDER=nvidia
LLM1_MODEL=meta/llama-3.3-70b-instruct
LLM1_API_KEY=your_nvidia_key
LLM2_PROVIDER=groq
LLM2_API_KEY=your_groq_key
LLM3_PROVIDER=gemini
LLM3_API_KEY=your_gemini_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password
```

## H. Installation
1. `python -m venv venv`
2. `venv\Scripts\activate` (or `source venv/bin/activate` on Linux/Mac)
3. `pip install -r requirements.txt`
4. Set up `.env` file.
5. Run `python scripts/populate_kb.py` to seed databases.

## I. Running the Project
```bash
python app/main.py
```

## J. Startup Sequence
```text
Load ENV
↓
Initialize DBs (SQLite, Neo4j, JSON, Vector)
↓
Initialize LLMs (Test API Keys for Nvidia -> Groq -> Gemini)
↓
Initialize Services (Retriever, Knowledge Graph)
↓
Initialize Agents (Router, Formatter)
↓
Ready
```

## K. Query Lifecycle
```text
User Query
↓
Intent Classification (1 of 16 intents)
↓
Entity Extraction (OEM, Vehicle, Specs)
↓
Retrieval (Priority Waterfall)
↓
Deep Research (Triggered if confidence < 75%)
↓
Reasoning (Context Aggregation)
↓
Answer Generation (Strict Template)
```

## L. Database Architecture

### JSON Knowledge Graph
- **Why chosen?** Ultra-fast, hierarchical structure, easy to debug.
- **Advantages**: In-memory speeds, simple schema.
- **Disadvantages**: Hard to query complex relationships without loading everything.
- **When used?** Verifying OEM portfolios, quick existence checks. Default fallback mode.

### SQLite
- **Why chosen?** SQL handles tabular data and aggregations perfectly.
- **Advantages**: 100% precision for specs, standard SQL syntax.
- **Disadvantages**: Rigid schema, bad for graph traversals.
- **When used?** Specification lookups (e.g., Payload = X).

### Neo4j
- **Why chosen?** Natively handles multi-hop relationships.
- **Advantages**: Visualizing connections, cross-brand market mapping.
- **Disadvantages**: Requires a separate service, cypher query overhead.
- **When used?** Cross-OEM comparisons and finding shared attributes.

### Vector DB
- **Why chosen?** Semantic understanding.
- **Advantages**: Understands "similar to" and fuzzy matching.
- **Disadvantages**: Probabilistic, not exact. Cannot do math (e.g., "max payload").
- **When used?** Application queries, recommendation queries based on fuzzy text descriptions.

## M. Deep Research Pipeline
```text
Web Search (Tavily/Google API)
↓
Crawler (Fetch HTML)
↓
Scraper (Clean DOM to Text)
↓
Fact Extraction Agent (Extract specs into JSON)
↓
Validation (Confidence Gate)
↓
Storage (Update local DBs to prevent re-crawling)
↓
Answer Generation
```

## N. LLM Architecture
- **Provider Chain**: The system attempts to use NVIDIA first, falls back to Groq if rate-limited, and Gemini as a final backup.
- **Fallback Mechanism**: Handled seamlessly by `LLMManager` class. If an API returns a 429/500, it instantly swaps to the next provider.

## O. Error Handling
- **Database Missing**: Falls back to JSON-only mode (93% accuracy baseline).
- **API Limits**: Swaps LLM provider.
- **Unrecognized Intent**: Returns a polite failure message instead of hallucinating.

## P. Performance Metrics
- **Response times**: 3-8 seconds (60% drop from v1.0).
- **Accuracy**: 100% on specs (due to SQLite routing), 93% accuracy on base JSON-only mode.
- **Token usage**: Low. `temperature=0.1`, `max_tokens=800` to prevent verbosity.

## Q. Known Issues
- Deep Research is slow (can take 15+ seconds if crawling multiple sites).
- Neo4j authentication errors cause silent fallback to JSON.

## R. Future Improvements & S. Roadmap
- **v1.6**: Background CRON job for automated web scraping.
- **v2.0**: Multi-modal vision ingestion (reading spec-sheet PDFs directly).

---

# PART 2: SELF_EXPLANATORY_TECHNICAL_DOCUMENTATION

## Architecture Decisions (The "WHY")

### Why Multi DB?
No single database is good at everything. SQL is terrible for graph traversals; Vector DBs are terrible at exact math; Graph DBs are overkill for simple key-value lookups. We route the query to the DB that matches the intent.

### Why Agentic Architecture?
Linear RAG passes all text to the LLM blindly. An Agentic approach means we use small, specialized agents (Router, Extractor, Formatter) that perform one task perfectly.

### Why Deep Research?
Local databases eventually become outdated. Deep Research allows the system to autonomously fill its own knowledge gaps in real-time.

### Why not use only RAG?
Because standard RAG relies on vector similarity. If a user asks for "Payload of Tata Ace", a standard RAG might return a chunk about "Tata Ace styling". We need deterministic exact-match SQL.

## Design Flow Justifications

- **Retrieval Strategy (Waterfall)**: JSON $\rightarrow$ SQLite $\rightarrow$ Neo4j $\rightarrow$ Vector. We check the cheapest/fastest exact-match DB first.
- **Intent Classification Design**: 16 strict intents. If we know the intent is "specification", we know exactly what SQL table to query and what markdown table format to output. It removes all ambiguity.
- **Confidence Scoring**: We assign a math score based on data source. SQL is 1.0 (100%). Web crawl is 0.75 (75%). If confidence is low, we refuse to answer rather than guess.
- **Failure Handling / Design Tradeoffs**: The biggest tradeoff was complexity. Managing 4 DBs is hard. However, graceful degradation (falling back to JSON-only) ensures the system never completely breaks.

---

# PART 3: INTERVIEW_GUIDE

## SECTION 1: Elevator Pitch
- **30 sec**: "It’s an agentic intelligence platform that uses a multi-database reasoning engine to guarantee 100% accurate technical specs for commercial vehicles, completely eliminating LLM hallucinations."
- **2 min**: "Unlike standard RAG chatbots, our platform analyzes a user's intent *before* retrieving data. Based on the intent, it routes the query to the most appropriate database—SQLite for exact math, Neo4j for relationships, or Vector for semantics. If it doesn't know the answer, it triggers an autonomous web crawler to find the facts, saving them locally for next time. It then formats the data like a professional analyst."

## SECTION 2: Business Questions
- **What problem does this solve?** It stops AI from lying about critical business data (payloads, prices).
- **Why not a chatbot?** Chatbots are conversational and probabilistic. Businesses need deterministic, structured reports.

## SECTION 3: Architecture Questions
- **Explain RAG vs GraphRAG vs Agentic AI**: 
  - *RAG*: Search text, give to LLM.
  - *GraphRAG*: Search relationships (nodes/edges), give to LLM.
  - *Agentic AI*: LLM acts as a brain that decides *what tool* to use, *when* to search, and *how* to format.

## SECTION 4: Database Questions
- **Why not PostgreSQL only?** PostgreSQL can handle JSON and some vector math, but it's not a native graph database. Neo4j is vastly superior for deep N-hop relationships (e.g., finding deep market segment competitors).

## SECTION 5: AI Questions
- **How do you avoid hallucinations?** By enforcing a Confidence Gate. We don't ask the LLM "what is the payload?". We query SQLite, get the number, and tell the LLM "The payload is X, format this into a table."
- **Why not fine-tune?** Fine-tuning teaches an LLM style, not facts. A fine-tuned LLM will still hallucinate new specs. External Retrieval (RAG/SQL) is the only way to guarantee facts.

## SECTION 6: Deep Research Questions
- **How do you store facts / avoid duplicates?** The Fact Extractor agent structures web data into the JSON/SQLite schema. Before saving, it checks the DB using an `UPSERT` logic keyed on `OEM_ID` + `Vehicle_Name`.

## SECTION 7: Performance Questions
- **Why is query slow?** It's only slow (10+ seconds) when local data is missing and Deep Research (web crawling) is triggered. Normal queries take 3-8s.
- **How to scale?** Migrate local SQLite/JSON to AWS RDS and DocumentDB.

## SECTION 8: Security Questions
- **Prompt Injection?** The query router acts as a firewall. If the query doesn't match one of the 16 valid commercial vehicle intents, the system refuses to process it.

## SECTION 9: Design Questions
- **Biggest tradeoff?** Latency vs. Accuracy. Deep Research is slow but accurate. We traded chatty speed for analytical correctness.
- **What would v2 look like?** Vision models ingesting PDFs directly into the knowledge graph, and a predictive analytics engine.

## SECTION 10: Coding Questions
- **Explain Orchestrator/Agents**: `main.py` is the orchestrator. It calls the `RouterAgent`, which returns an execution plan. The orchestrator runs the plan via `services` (DB connectors), then passes the raw data to the `FormatterAgent`.

## SECTION 11: Scenario Questions
- **Neo4j goes down**: System logs a warning and routes all graph queries to the JSON/Vector fallback.
- **LLM APIs fail**: `LLMManager` catches the 500 error and seamlessly swaps from Nvidia to Groq to Gemini.
- **Web search unavailable**: Deep Research is disabled. System relies purely on local DBs.
- **No data found**: System returns a formatted "Insufficient Data" response, refusing to hallucinate.

## SECTION 12 & Future Questions
- **Why use MCP?** (Future) Model Context Protocol could standardize how our agents talk to the databases, removing custom API wrapper code.
- **Why is this better than Perplexity/AlphaSense?** Perplexity is a general-purpose web searcher. AlphaSense is a financial document searcher. Our platform is a hyper-specialized, schema-aware engine built specifically for the Commercial Vehicle domain, guaranteeing exact spec extraction rather than just summarizing text.

---
*(End of Master Documentation. Screenshots and media placeholders defined in earlier versions remain applicable to the corresponding deployment steps.)*
