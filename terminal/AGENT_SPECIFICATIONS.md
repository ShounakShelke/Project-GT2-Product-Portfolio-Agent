# 🤖 Agent Specifications: Deep Research Intelligence Platform (v1.5)

## 📌 Overview
The platform utilizes a **Multi-Agent Orchestration** pattern. Instead of a single monolithic LLM call, the system decomposes the request into specialized tasks handled by autonomous agents. This ensures modularity, easier debugging, and higher factual precision.

---

## 🛠️ Agent Detailed Specifications

### 1. Intent Classifier
- **Purpose**: Categorize the user query into a deterministic intent.
- **Inputs**: Raw User Query (String).
- **Outputs**: Intent Label (e.g., `portfolio_query`, `specification_query`).
- **Responsibilities**: 
    - Map queries to one of 16 production intents.
    - Ensure no `unknown` intents are returned (fallback to `general_question`).
- **Dependencies**: `LLMManager`.

### 2. Entity Extractor
- **Purpose**: Identify and normalize key parameters from the query.
- **Inputs**: Raw User Query (String).
- **Outputs**: Entity Map (`{OEM: [], Vehicle: [], Specification: [], Market: []}`).
- **Responsibilities**: 
    - Extract specific OEM and Vehicle names.
    - Use `entity_aliases.json` to normalize names (e.g., "Ace EV" $\rightarrow$ "Tata Ace EV").
- **Dependencies**: `LLMManager`, `entity_aliases.json`.

### 3. Query Router
- **Purpose**: Orchestrate the retrieval sequence based on intent and entities.
- **Inputs**: Intent (String), Entities (Dict).
- **Outputs**: Aggregated Context (JSON), Bypass Flag (Boolean).
- **Responsibilities**: 
    - Determine which databases to query (JSON KG, Neo4j, SQLite, Vector).
    - Implement the "Waterfall" retrieval priority.
    - Trigger the Deep Research pipeline if a context gap is detected.
- **Dependencies**: `JsonKnowledgeGraphService`, `SQLiteService`, `Neo4jService`, `VectorService`.

### 4. Crawler Agent
- **Purpose**: Discover and retrieve high-authority web sources.
- **Inputs**: Search Query (String).
- **Outputs**: List of URLs and Raw HTML/Text.
- **Responsibilities**: 
    - Interface with Tavily/Search APIs.
    - Filter for high-authority automotive and OEM domains.
    - Handle pagination and discovery of deep links.
- **Dependencies**: `Tavily API`, `CrawlerService`.

### 5. Fact Extraction Agent
- **Purpose**: Transform unstructured web content into structured JSON.
- **Inputs**: Raw HTML/Text (String).
- **Outputs**: Structured Fact JSON (following `kg_schema.json`).
- **Responsibilities**: 
    - Extract technical specs, portfolio hierarchies, and market data.
    - Remove noise (ads, navigation menus).
    - Ensure data conforms to the platform's internal schema.
- **Dependencies**: `LLMManager`, `kg_schema.json`.

### 6. Formatter Agent
- **Purpose**: Convert raw aggregated data into a professional analyst report.
- **Inputs**: Aggregated Context (JSON), Intent (String), Query (String).
- **Outputs**: Final Markdown Report (String).
- **Responsibilities**: 
    - Apply strict, intent-specific templates (Tables, Bullets).
    - Enforce the "No-Leak" policy (No mentions of AI/Context).
    - Remove all marketing fluff and introductions.
- **Dependencies**: `LLMManager`.

### 7. Deep Research Agent
- **Purpose**: Plan and execute complex, multi-step analytical queries.
- **Inputs**: Complex Query (String).
- **Outputs**: Comprehensive Research Report.
- **Responsibilities**: 
    - Break down a complex query into sub-questions.
    - Coordinate between the Crawler and Fact Extraction agents.
    - Synthesize findings from multiple sources into a strategic analysis.
- **Dependencies**: `CrawlerAgent`, `FactExtractionAgent`, `LLMManager`.

### 8. Knowledge Graph Agent
- **Purpose**: Manage the structural integrity of the JSON KG.
- **Inputs**: New Facts (JSON).
- **Outputs**: Updated `Company_Product_Details_KG.json`.
- **Responsibilities**: 
    - Merge new data into existing hierarchies without duplicates.
    - Validate structural consistency.
- **Dependencies**: `JsonKnowledgeGraphService`.

### 9. Vector Update Agent
- **Purpose**: Maintain the semantic search index.
- **Inputs**: New Textual Data (String).
- **Outputs**: Updated Vector Embeddings.
- **Responsibilities**: 
    - Generate embeddings for new vehicle descriptions.
    - Update the FAISS/Chroma index.
- **Dependencies**: `VectorService`, `Embedding Model`.

### 10. Validation Agent
- **Purpose**: Verify the factual accuracy of the generated answer.
- **Inputs**: Final Answer (String), Ground Truth Context (JSON).
- **Outputs**: Confidence Score / Correction Suggestions.
- **Responsibilities**: 
    - Cross-reference the LLM output against the retrieved facts.
    - Flag hallucinations or contradictions.
- **Dependencies**: `LLMManager`.

---

## 🚀 Future Enhancements
- **Self-Correction Loop**: Integrate the Validation Agent directly into the `RAGPipeline` to auto-correct answers before delivery.
- **Incremental Crawling**: Implement a scheduler for the Crawler Agent to update the KG weekly.
- **Trust Scoring**: Add a `SourceTrustScorer` to weight web data based on domain authority.