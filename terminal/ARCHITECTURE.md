# 🏗️ System Architecture: Deep Research Product Portfolio Intelligence Platform (v1.5)

## 📌 Overview
The platform is built on an **Agentic RAG (Retrieval-Augmented Generation)** architecture. Unlike linear RAG pipelines, this system uses a **Reasoning-First** approach where the query is analyzed for intent and entities before any retrieval is attempted. This ensures that the system uses the most efficient data source for the specific type of question asked.

---

## 🗺️ High-Level Architecture Diagram

```mermaid
graph TD
    User((User Query)) --> QL[Query Layer]
    
    subgraph Reasoning_Layer [Reasoning Layer]
        QL --> IC[Intent Classifier]
        QL --> EE[Entity Extractor]
        IC --> QR[Query Router]
        EE --> QR
    end
    
    subgraph Retrieval_Layer [Retrieval Layer]
        QR --> JSON[JSON Knowledge Graph]
        QR --> NEO[Neo4j Graph DB]
        QR --> SQL[SQLite Technical DB]
        QR --> VEC[Vector Store]
    end
    
    subgraph Research_Layer [Deep Research Layer]
        QR -->|Context Gap| CRA[Crawler Agent]
        CRA --> WEB[Web Search API]
        WEB --> EXT[Fact Extraction Agent]
        EXT --> KB_UP[Knowledge Base Update]
    end
    
    subgraph Generation_Layer [Generation Layer]
        JSON --> AGG[Context Aggregator]
        NEO --> AGG
        SQL --> AGG
        VEC --> AGG
        EXT --> AGG
        AGG --> FA[Formatter Agent]
        FA --> Final[Professional Analyst Report]
    end
    
    Final --> User
```

---

## 🛠️ Layer Specifications

### 1. Query Layer
The entry point of the system. It handles the raw user input and passes it to the reasoning layer. It is designed to be lightweight and agnostic of the underlying LLM.

### 2. Reasoning Layer (The Brain)
This layer transforms a natural language query into a structured execution plan.
- **Intent Classifier**: Maps the query to one of 16 deterministic intents (e.g., `portfolio_query`, `specification_query`).
- **Entity Extractor**: Identifies key parameters such as `OEM`, `Vehicle`, `Specification`, and `Market`.
- **Query Router**: The orchestrator that decides which databases to hit based on the intent and entities.

### 3. Retrieval Layer (Multi-DB Strategy)
The system employs a hybrid retrieval strategy to balance speed and precision:
- **JSON KG**: Used for fast, hierarchical lookups (OEM $\rightarrow$ Category $\rightarrow$ Product).
- **Neo4j**: Used for relationship mapping and cross-OEM comparisons.
- **SQLite**: Used for high-precision technical specifications.
- **Vector DB**: Used for semantic search and application-based queries.

### 4. Deep Research Layer (Agentic Enrichment)
When local data is insufficient or the intent is `deep_research_query`, the system triggers an agentic loop:
- **Crawler Agent**: Discovers high-authority sources on the web.
- **Fact Extraction Agent**: Parses HTML/Text into structured JSON.
- **Knowledge Update**: New facts are fed back into the local knowledge bases to prevent redundant future searches.

### 5. Generation Layer (The Analyst)
The final stage where raw data is converted into intelligence.
- **Context Aggregator**: Merges data from all retrieval sources into a single context window.
- **Formatter Agent**: Applies strict, intent-specific templates. It removes all "AI fluff" and ensures the output looks like a professional industry report.

---

## 🚀 Design Principles

### 🎯 Determinism over Probability
By using a fixed set of 16 intents, the system avoids the unpredictability of standard LLM chatbots. The output format for a `specification_query` is always a table, regardless of the LLM provider.

### ⚡ Latency Optimization
- **Lazy Loading**: LLM providers are only instantiated upon the first request.
- **Bypass Logic**: Simple specification queries bypass the LLM entirely if an exact match is found in SQLite.
- **Priority Chain**: Automatic failover between Gemini $\rightarrow$ Nvidia $\rightarrow$ Groq.

### 🛡️ No-Leak Policy
The architecture strictly separates the **Reasoning** (internal) from the **Formatting** (external). The user never sees the internal retrieval logs, confidence scores, or LLM prompts.