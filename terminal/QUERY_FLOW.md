# 🔄 Query Execution Flow: Deep Research Intelligence Platform (v1.5)

## 📌 Overview
The query flow is designed to be **deterministic**. Instead of passing a query directly to an LLM, the system decomposes the request into a structured execution plan. This prevents hallucinations and ensures that technical data is retrieved from the correct database.

---

## 🗺️ Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant QL as Query Layer
    participant RL as Reasoning Layer (IC + EE)
    participant QR as Query Router
    participant DB as Multi-DB Layer
    participant DR as Deep Research Agent
    participant FA as Formatter Agent

    User->>QL: Enters Query
    QL->>RL: Pass Raw Text
    RL->>RL: Classify Intent (1 of 16)
    RL->>RL: Extract Entities (OEM, Vehicle, etc.)
    RL->>QR: Pass Intent + Entities
    QR->>DB: Execute Prioritized Retrieval
    DB-->>QR: Return Structured Data
    
    alt Context Gap Detected
        QR->>DR: Trigger Web Research
        DR->>DR: Crawl & Extract Facts
        DR-->>QR: Return Enriched Data
    end
    
    QR->>FA: Pass Aggregated Context + Intent
    FA->>FA: Apply Professional Template
    FA-->>User: Deliver Analyst Report
```

---

## 🛠️ Step-by-Step Execution Detail

### 1. Query Input & Pre-processing
The system receives the raw string. Basic cleaning is performed to remove noise, and the query is passed to the Reasoning Layer.

### 2. Intent Classification (The Filter)
The `IntentClassifier` maps the query to one of 16 deterministic intents. 
- **Example**: "What is the payload of Tata Ace EV?" $\rightarrow$ `specification_query`.
- **Why**: This determines the output format and the retrieval priority.

### 3. Entity Extraction (The Parameters)
The `EntityExtractor` identifies the "Who" and "What".
- **Example**: `OEM: Tata Motors`, `Vehicle: Tata Ace EV`, `Specification: Payload`.
- **Why**: These entities act as keys for database lookups.

### 4. Routing & Retrieval (The Search)
The `QueryRouter` uses the intent and entities to hit the databases in a specific order (see `RETRIEVAL_FLOW.md`). It aggregates results from JSON KG, SQLite, and Neo4j.

### 5. Deep Research Trigger (The Enrichment)
If the local databases return null or the intent is `deep_research_query`, the system triggers the `CrawlerService`. It searches the web, extracts facts, and updates the local KB.

### 6. Context Aggregation
All retrieved data (Local + Web) is merged into a structured JSON object. This object contains the "Ground Truth" that the LLM is allowed to use.

### 7. Professional Formatting (The Final Polish)
The `FormatterAgent` takes the aggregated data and the original intent. It applies a strict template (e.g., a table for specifications) and removes all AI-generated fluff.

---

## 🛡️ Error Handling & Fallbacks
- **Intent Mismatch**: If classification fails, it defaults to `general_question`.
- **Data Gap**: If no data is found locally or on the web, the system returns a professional "Data unavailable" message rather than hallucinating.
- **LLM Failure**: The `LLMManager` automatically fails over from Gemini $\rightarrow$ Nvidia $\rightarrow$ Groq.