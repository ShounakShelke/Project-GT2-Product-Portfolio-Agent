# README.md

**Path:** `apps\backend\Chatbot_v2\README.md`

# OEM Product Portfolio Intelligence Agent (v1.5)

A high-fidelity RAG system designed to scrape, store, and retrieve detailed commercial vehicle portfolio data for major OEMs.

## 🚀 Key Features (v1.5)

- **Deep Research Pipeline**: Autonomous scraping of 34+ OEMs using a detailed KG schema (Technical Specs, Commercial Info, EV Specs).
- **Provider-Agnostic LLM Chain**: Configurable priority fallback chain (e.g., NVIDIA $\rightarrow$ Groq $\rightarrow$ Gemini) with startup health checks.
- **Hybrid Retrieval**: Integrated search across JSON Knowledge Graph, SQLite, Neo4j, and Vector databases.
- **Intelligent Comparison**: Advanced entity extraction with alias mapping to handle vehicle variants and OEM names.
- **LLM Fill Mode**: Grounded responses that use internal LLM knowledge as a last resort, clearly marked as `[LLM-INFERRED]`.

## 🛠️ Configuration

Configure your providers in `.env`:
```env
LLM1_PROVIDER=nvidia
LLM1_MODEL=meta/llama-3.3-70b-instruct
LLM1_API_KEY=your_key
LLM1_BASE_URL=https://integrate.api.nvidia.com/v1

LLM2_PROVIDER=groq
LLM2_MODEL=llama-3.3-70b-versatile
LLM2_API_KEY=your_key
LLM2_BASE_URL=https://api.groq.com/openai/v1

LLM3_PROVIDER=gemini
LLM3_MODEL=gemini-2.0-flash
LLM3_API_KEY=your_key
LLM3_BASE_URL=https://generativelanguage.googleapis.com
```

## 📈 Knowledge Base Population

To populate the databases with the 34 target companies:
```bash
python scripts/populate_kb.py