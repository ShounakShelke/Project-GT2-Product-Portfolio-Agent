# 🎓 Interview Preparation Guide: Deep Research Product Portfolio Intelligence Platform (v1.5)

## 📌 Introduction
This document is designed to help you articulate the technical decisions, architectural trade-offs, and the engineering journey of the **Deep Research Product Portfolio Intelligence Platform**. It transforms the project from a 'coding exercise' into a 'professional engineering case study.'

---

## 🎯 1. The Core Problem Statement
**Question**: *What problem does this project solve?*

**Answer**: 
Standard RAG (Retrieval-Augmented Generation) chatbots often suffer from three main issues:
1. **Hallucinations**: They guess technical specs when data is missing.
2. **Inconsistency**: The format of the answer changes every time.
3. **Lack of Depth**: They cannot handle complex, multi-step research (e.g., comparing three different OEMs across five technical parameters).

**The Solution**: I built a **Reasoning-First Agentic Platform**. Instead of just retrieving and summarizing, the system first classifies the **Intent**, extracts **Entities**, and then executes a **Prioritized Multi-DB Retrieval** strategy. This ensures that technical specs come from a relational DB (SQLite), hierarchies from a Knowledge Graph (JSON/Neo4j), and gaps are filled via an autonomous Deep Research pipeline.

---

## 🏗️ 2. Architectural Justifications (The 'Why')

### Why a Multi-DB Architecture?
**Question**: *Why not just use a Vector Database for everything?*

**Answer**: Vector DBs are probabilistic; they find 'similar' things, not 'exact' things. In the automotive industry, a payload of `600kg` is fundamentally different from `800kg`. 
- **SQLite**SQLite** provides **Absolute Precision** for technical specs.
- **JSON KG** provides **Structural Integrity** for product hierarchies.
- **Neo4j** provides **Relational Intelligence** for competitor mapping.
- **Vector DB** provides **Semantic Discovery** for application-based queries.
By using a hybrid approach, I achieved 100% factual accuracy for specs while maintaining the flexibility of semantic search.

### Why Deterministic Intents?
**Question**: *Why not let the LLM decide how to answer?*

**Answer**: To eliminate 'AI fluff' and ensure professional consistency. By mapping every query to one of **16 specific intents**, I can enforce strict output templates. A `specification_query` will *always* be a table; a `portfolio_query` will *always* be a hierarchical list. This removes the 'conversational' nature of the AI and turns it into a professional intelligence tool.

### Why Agentic Deep Research?
**Question**: *Why not just use a search API?*

**Answer**: A search API returns links; a Deep Research Agent returns **structured facts**. My pipeline doesn't just search; it:
1. Discovers high-authority sources.
2. Crawls the HTML.
3. Extracts specific facts using a schema.
4. Updates the local Knowledge Base.
This turns the system into a self-evolving intelligence platform.

---

## ⚡ 3. Technical Challenges & Trade-offs

### Challenge: Latency vs. Accuracy
**Trade-off**: Deep research is slow (seconds), while SQLite is fast (milliseconds).
**Solution**: I implemented a **Waterfall Retrieval Strategy**. The system only triggers the expensive Deep Research agent if the local DBs return a 'Context Gap'. This ensures simple queries are near-instant, while complex ones are thorough.

### Challenge: LLM Reliability
**Trade-off**: Different LLMs have different strengths (Gemini is fast, Llama is precise).
**Solution**: I built a **Dynamic LLM Priority Chain**. The system attempts the primary provider and automatically fails over to the secondary and tertiary providers without the user noticing.

---

## ❓ 4. Top Interview Questions & Answers

### Category: Architecture
**Q1: How do you handle entity normalization (e.g., 'Ace EV' vs 'Tata Ace Electric')?**
**A**: I implemented an `entity_aliases.json` registry. The Entity Extractor maps all variations to a single 'Canonical Name' before querying the databases, ensuring no data is missed due to naming differences.

**Q2: How do you prevent the LLM from hallucinating when data is missing?**
**A**: I use a 'Ground Truth' constraint. The LLM is provided with a structured context and a strict system prompt: *'If the data is not in the provided context, state that it is unavailable. Do not guess.'*

**Q3: Why use a JSON KG instead of just a SQL table for portfolios?**
**A**: Portfolios are naturally hierarchical (OEM $\rightarrow$ Category $\rightarrow$ Model $\rightarrow$ Variant). Representing this in SQL requires complex joins. A JSON KG allows for O(1) traversal of the product tree.

### Category: LLM & Prompt Engineering
**Q4: How did you reduce token usage and cost?**
**A**: I implemented three optimizations:
1. **Temperature=0.1**: Reduced randomness and verbosity.
2. **Max Tokens=800**: Capped the response length.
3. **Strict Templates**: By telling the LLM to 'Use bullets, no intro, no conclusion', I reduced the output token count by ~60%.

**Q5: What is the 'No-Leak' policy?**
**A**: It is a prompt engineering constraint that prevents the AI from saying things like 'Based on the provided context...' or 'As an AI...'. This makes the output look like it was written by a human analyst.

### Category: Databases
**Q6: When would you use Neo4j over SQLite in this project?**
**A**: When the query is about relationships. For example, 'Which vehicles from different OEMs compete in the 1-ton electric segment?' Neo4j can traverse the `COMPETES_WITH` edge across different OEM nodes instantly.

**Q7: How do you ensure data consistency across 4 different databases?**
**A**: I created a master `populate_kb.py` script. It acts as the Single Source of Truth (SSOT). When a new vehicle is added, the script updates the JSON KG, inserts the specs into SQLite, and creates the nodes/edges in Neo4j simultaneously.

---

## 🚀 5. Lessons Learned
1. **Data Quality > Model Size**: A small model with a perfect Knowledge Graph outperforms a huge model with poor data.
2. **Determinism is Key**: In professional tools, consistency is more valuable than 'creativity'.
3. **Modular Agents**: Breaking the pipeline into Intent $\rightarrow$ Entity $\rightarrow$ Router $\rightarrow$ Formatter makes the system 10x easier to debug.