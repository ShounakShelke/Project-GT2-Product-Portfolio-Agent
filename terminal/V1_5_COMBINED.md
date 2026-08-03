# 🚀 Product Portfolio Intelligence Agent - v1.5 Combined Documentation

This document combines all technical reports, research, and guides specifically for version 1.5 of the Product Portfolio Intelligence Agent.

---

## 1. Research & Evolution Report (v1.0 $\rightarrow$ v1.5)
*(Source: RESEARCH_09_JUNE_V1_5.md)*

### 📌 Executive Summary
The Product Portfolio Intelligence Platform has evolved from a basic RAG chatbot (v1.0) into a professional-grade **Deep Research Intelligence Platform (v1.5)**. The primary shift was moving from "Probabilistic Generation" to "Deterministic Intelligence."

### 📈 The Evolution Journey
- **v1.0: The Basic RAG (The Prototype)**: Simple `Query` $\rightarrow$ `Vector Search` $\rightarrow$ `LLM Summary`. High hallucination rate and inconsistent formatting.
- **v1.1 - v1.3: The Hybrid Era (The Optimization)**: Introduced SQLite for specs and Neo4j for relationships. Added Entity Extraction and a web crawler.
- **v1.5: The Intelligence Platform (The Production State)**: Implemented 16 specific intents, Analyst-Grade Formatting, LLM Priority Chain (Gemini $\rightarrow$ Nvidia $\rightarrow$ Groq), and Performance Tuning.

### 🛠️ Major Architectural Shifts
1. **From "Chat" to "Intelligence"**: The `FormatterAgent` ensures output looks like it came from a Senior Automotive Analyst.
2. **The "Waterfall" Retrieval Strategy**: Priority chain: `JSON KG` $\rightarrow$ `SQLite` $\rightarrow$ `Neo4j` $\rightarrow$ `Vector` $\rightarrow$ `Web`.
3. **Deterministic Routing**: 16 intents eliminate "I'm not sure" responses.

### 📊 Performance Metrics (v1.5)
| Metric | v1.0 (Baseline) | v1.5 (Current) | Improvement |
| :--- | :--- | :--- | :--- |
| **Spec Accuracy** | ~70% | **100%** | $\uparrow$ 30% |
| **Avg. Response Time** | 15-20s | **3-8s** | $\downarrow$ 60% |
| **Token Usage** | High (Verbose) | **Low (Concise)** | $\downarrow$ 70% |
| **Formatting** | Random | **Deterministic** | $\text{Fixed}$ |

---

## 2. System Overview & Configuration
*(Source: chatbot_module_v1.5/README.md)*

### 🚀 Key Features
- **Deep Research Pipeline**: Autonomous scraping of 34+ OEMs using a detailed KG schema.
- **Provider-Agnostic LLM Chain**: Configurable priority fallback chain.
- **Hybrid Retrieval**: Integrated search across JSON KG, SQLite, Neo4j, and Vector databases.
- **Intelligent Comparison**: Advanced entity extraction with alias mapping.
- **LLM Fill Mode**: Grounded responses marked as `[LLM-INFERRED]`.

### 🛠️ Configuration
Configure providers in `.env` using `LLM1_PROVIDER`, `LLM2_PROVIDER`, etc.

---

## 3. Compatibility & Evaluation
*(Source: chatbot_module_v1.5/compatibility_report.md)*

| Mode | Works | Notes |
|---|---|---|
| JSON Only | Yes | Achieves 93% accuracy. Default recommended mode. |
| JSON + SQLite | Yes | SQLite provides relational fallback. |
| JSON + Neo4j | Yes | Neo4j handles complex graph queries. |
| Full System | Yes | All databases enabled. Scraper kicks in if all DBs fail. |

---

## 4. Demo & Usage Guide
*(Source: chatbot_module_v1.5/DEMO.md)*

### 🏗️ Architecture
- **Query Router**: Classifies intent.
- **Entity Extractor**: Identifies OEMs, products, and metrics.
- **JSON Knowledge Graph**: Primary data source.
- **Neo4j/SQLite**: Specialized data sources.
- **LLM Manager**: Handles fallback between providers.

### 🔍 Example Queries
- **OEM Info**: "tell me about tata motors cv"
- **Product Listing**: "list all products of eicher"
- **Specifications**: "payload of intra v50"
- **Comparisons**: "compare ace gold and dost+"
- **Recommendations**: "best electric cargo vehicle"
- **Market Queries**: "competitors of tata"
- **Brochure Queries**: "show brochure of ace gold"
- **Portfolio Queries**: "create portfolio of tata motors cv"

---

## 🖼️ Visual Assets Placeholders
*(To be generated/inserted later)*

- [ ] **Diagram**: System Architecture Flow (v1.5)
- [ ] **Table**: Detailed OEM Coverage Matrix
- [ ] **Chart**: Response Time Comparison (v1.0 vs v1.5)
- [ ] **Image Description**: Flowchart of the Waterfall Retrieval Strategy
- [ ] **Screenshots**: Terminal outputs for each query intent listed in the Demo section.