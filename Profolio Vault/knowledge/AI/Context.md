# Context.md

**Path:** `knowledge\AI\Context.md`

---
title: "Project Context"
created: 2026-07-20
tags: [ai-context, project-background]
related: [SystemOverview, ArchitectureSummary, TechStack]
---

# 🌍 Project Context

## What is Profolio?

**Profolio** is an enterprise-grade, AI-powered **Product Portfolio Intelligence Platform** for the commercial vehicle industry. It combines a 16-stage agentic research pipeline with a Neo4j Knowledge Graph, GraphRAG hybrid retrieval, and a ChatGPT-inspired UI to deliver instant, evidence-grounded answers about OEM portfolios, competitive benchmarking, procurement decisions, and fleet intelligence.

## Organization

**Tata Motors Digital AI Labs**

## Purpose

Cover India's entire commercial vehicle ecosystem:
- Tata Motors CV
- Ashok Leyland
- BharatBenz
- Eicher
- Mahindra
- Volvo Trucks
- Scania
- MAN
- Force Motors
- Piaggio
- And more

## Key Challenges Solved

1. **Information Fragmentation** — OEM data scattered across PDFs, websites, and brochures
2. **Manual Research** — Engineers spending hours comparing specs
3. **Stale Intelligence** — Knowledge graphs that don't evolve
4. **Multi-source Conflicts** — Different sources reporting different specs
5. **Procurement Complexity** — Fleet managers need evidence-based decisions

## Architecture Philosophy

- **Agentic First** — 16 specialized agents collaborate for research
- **Knowledge Graph Centric** — Neo4j as persistent intelligence layer
- **GraphRAG** — Hybrid retrieval combining vectors, graphs, and structured data
- **Multi-LLM** — Fallback chains for resilience
- **Streaming** — Real-time NDJSON updates during queries

## Related Documents

- [[knowledge/AI/SystemOverview|System Overview]]
- [[knowledge/AI/ArchitectureSummary|Architecture Summary]]
- [[knowledge/AI/TechStack|Tech Stack]]
- [[knowledge/Architecture/SystemArchitecture|System Architecture]]

