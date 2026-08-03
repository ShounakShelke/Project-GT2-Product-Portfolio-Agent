# Project Report: Deep Research Product Portfolio Intelligence Platform

## Abstract
This report details the architectural transformation of a traditional RAG-based LLM chatbot into a deterministic, multi-agent Deep Research Product Portfolio Intelligence Platform. By enforcing a strict Confidence Gate, pushing the LLM to the absolute end of the pipeline, and deploying specialized scraping and parsing agents, the platform achieves zero-hallucination, highly traceable data retrieval.

## Problem Statement
Traditional LLM pipelines conflate reasoning capabilities with knowledge retention, leading to uncontrollable hallucinations in enterprise contexts, particularly when answering complex, highly technical specification queries (e.g., commercial vehicle payloads and battery capacities).

## Objectives
1. Decouple the knowledge retrieval process from the LLM.
2. Implement a transparent Deep Research pipeline.
3. Establish a rigid Hybrid Retrieval hierarchy prioritizing deterministic databases (Graph, Relational) over probabilistic ones.
4. Guarantee absolute evidence validation and citation tracking.

## Architecture
The system employs a layered, multi-agent architecture:
- **Research Layer**: Planner, Crawler, Scraper, Discovery, PDF Agents.
- **Retrieval Layer**: Retriever Agent utilizing Redis, Neo4j, Vector DB, SQLite.
- **Validation Layer**: Fact Extraction, Validation, and Citation Agents.
- **LLM Layer**: Formatter Agent (invoked strictly for summarization).

## Implementation
The implementation relies on an `AgentOrchestrator` to govern the pipeline, leveraging an `EventTracker` to broadcast pipeline events (e.g., "Crawling tatamotors.com") directly to the CLI output, ensuring transparency.

## Deep Research Pipeline
When local databases lack sufficient data (Confidence < 75%), the Research Planner triggers a live extraction process:
1. **Website Discovery**: Resolves targets.
2. **Crawler/Scraper**: Ingests pages.
3. **Fact Extraction**: Extracts deterministic specifications.
4. **KG/Vector Updates**: Writes data back to local databases.

## Knowledge Graph & Hybrid Retrieval
Data is linked via `Neo4j` (relationships) and `SQLite` (structured specs). The Hybrid Retrieval sequence mandates that caching and explicit graph relationships are exhausted before semantic vector search is utilized.

## Confidence Gate & Reasoning Engine
A mathematical confidence score (0.0 - 1.0) is assigned based on trusted domain validation and source multiplicity.
- **> 90%**: Deterministic answer (LLM bypassed).
- **75% - 90%**: LLM utilized for formatting.
- **< 75%**: Deep Research invoked, or "Insufficient evidence" returned.

## Deployment
Dockerized with `docker-compose`, exposing a FastAPI gateway (`/chat`) and Kubernetes-ready `/health` checks targeting the data stores. CI/CD is managed via GitHub Actions.

## Advantages
- **Zero Hallucination**: Strict validation prevents LLM guessing.
- **Transparency**: Users observe exactly how data is sourced in real-time.
- **Cost Efficient**: Bypasses LLMs on cached or highly confident deterministic queries.

## Limitations
- Latency spikes when real-time Deep Research (crawling/parsing) is invoked.
- Crawler efficacy depends on target website DOM structures.

## Future Scope
- **Databricks Integration**: Large-scale batch processing of OEM PDFs.
- **Recommendation Agent**: Advanced product comparisons leveraging the expanded Knowledge Graph.
