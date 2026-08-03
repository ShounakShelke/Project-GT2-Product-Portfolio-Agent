# 🤖 Deep Research Product Portfolio Intelligence Platform (v1.5)

[![Version](https://img.shields.io/badge/version-1.5-blue.svg)](#)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](#)
[![Architecture](https://img.shields.io/badge/architecture-Agentic_RAG-orange.svg)](#)

## 📌 Project Overview
The **Deep Research Product Portfolio Intelligence Platform** is a production-grade agentic system designed to provide high-fidelity, technical intelligence on Commercial Vehicle (CV) portfolios. Unlike standard chatbots, this platform utilizes a **Multi-Database Retrieval Strategy** and a **Deterministic Intent Engine** to deliver analyst-grade reports with zero "AI fluff."

The system transforms raw OEM data into structured intelligence, specializing in portfolios, technical specifications, product comparisons, and market analysis.

---

## ✨ Key Features

### 🧠 Deterministic Intent Engine
The platform classifies every query into one of **16 specific intents** (e.g., `portfolio_query`, `specification_query`, `deep_research_query`). This ensures that the routing and formatting are deterministic and professional.

### 📚 Multi-DB Hybrid Retrieval
To ensure 100% accuracy, the system queries multiple data sources in a prioritized sequence:
- **JSON Knowledge Graph**: For hierarchical OEM $\rightarrow$ Category $\rightarrow$ Product structures.
- **Neo4j Graph DB**: For complex relationships and cross-OEM mapping.
- **SQLite**: For precise technical specifications (Payload, GVW, Battery).
- **Vector DB**: For semantic search and application-based queries.
- **Deep Research Crawler**: Real-time web extraction for missing or latest data.

### 🛠️ Agentic Reasoning Layer
The platform employs a chain of specialized agents:
- **Intent Classifier**: Maps queries to production intents.
- **Entity Extractor**: Identifies OEMs, Vehicles, and Specs.
- **Query Router**: Orchestrates the multi-DB retrieval sequence.
- **Formatter Agent**: Applies strict industry-analyst templates (No intros, no conclusions).

### ⚡ Performance Optimized
- **Lazy LLM Initialization**: Providers are loaded only when needed.
- **Priority Chain**: Automatic fallback between Gemini $\rightarrow$ Nvidia $\rightarrow$ Groq.
- **Token Efficiency**: Strict `max_tokens` and `temperature=0.1` settings to reduce latency and cost.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core Logic |
| **LLMs** | Gemini 1.5 Flash, Gemma-4, Llama 3.3 | Reasoning & Formatting |
| **Graph DB** | Neo4j | Relationship Mapping |
| **Relational DB** | SQLite | Technical Specifications |
| **Knowledge Base** | JSON KG | Product Hierarchy |
| **Vector Store** | FAISS / Chroma | Semantic Retrieval |
| **Web Research** | Tavily / Custom Crawler | Real-time Data Enrichment |

---

## 🚀 Getting Started

### 1. Installation
```bash
# Clone the repository
git clone <repo-url>
cd "Product Portfolio Agent"

# Install dependencies
pip install -r chatbot_module/requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the `chatbot_module/` directory:
```env
# LLM Priority Chain
LLM1_PROVIDER=gemini
LLM1_MODEL=gemini-1.5-flash
LLM1_API_KEY=your_key

LLM2_PROVIDER=nvidia
LLM2_MODEL=google/gemma-4-31b-it
LLM2_API_KEY=your_key

LLM3_PROVIDER=groq
LLM3_MODEL=llama-3.3-70b-versatile
LLM3_API_KEY=your_key

# Database Config
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Search API
TAVILY_API_KEY=your_key
```

### 3. Running the Platform
```bash
python chatbot_module/app/main.py
```

---

## 📋 Example Queries

| Intent | Example Query | Expected Output Style |
| :--- | :--- | :--- |
| `portfolio_query` | "Give me the complete CV portfolio of Tata Motors." | Hierarchical List (Category $\rightarrow$ Product) |
| `specification_query` | "What is the payload of Tata Ace EV?" | Technical Fact Sheet (Table) |
| `product_comparison` | "Compare Tata Ace EV and Scania Electric truck." | Side-by-Side Table + Recommendation |
| `market_information` | "Who leads the electric truck market in India?" | Ranking Table + Key Takeaways |
| `recommendation_query` | "Best vehicle for last-mile delivery in Mumbai?" | Recommended Product + Pros/Cons |

---

## 📂 Folder Structure
```text
ROOT
├── chatbot_module/          # Production Source Code
│   ├── agents/              # Specialized AI Agents
│   ├── app/                 # Entry point and Orchestration
│   ├── pipelines/           # RAG and Research Pipelines
│   ├── services/            # DB and LLM Service Layers
│   ├── data/                # Local Knowledge Bases (JSON/SQLite)
│   └── tests/               # Benchmark and Regression Tests
├── docs/                    # Production Documentation
│   ├── archive/             # Deprecated files
│   └── reports/             # Audit and Performance reports
└── [Architecture Docs].md    # Root-level technical specs
```

---

## ⚠️ Known Limitations & Future Scope
- **Data Sparsity**: Local DBs require periodic population via `populate_kb.py`.
- **Search Latency**: Deep research depends on external API response times.
- **Future**: Implementation of Trust Scoring for web sources and Incremental Crawling.