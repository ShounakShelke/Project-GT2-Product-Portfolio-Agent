# Architecture

The Profolio Portfolio Project has been upgraded to a professional, production-grade architecture.

## Key Components

1. **Model Manager:** A centralized Singleton architecture for LLM integration. Ensures consistency and reduces duplicate code.
2. **Repository Context Manager:** Intelligent context retrieval reading from a local Obsidian Vault, ensuring the LLM only gets the data it needs.
3. **Answer Generation Engine:** An auto-formatting pipeline that detects query intent and formats answers appropriately (Comparisons, Tech Explanations, etc.).
4. **Portfolio Modes:** Four distinct modes of generation scaling from ultra-fast token-optimized bullets to comprehensive executive summaries with charts.

## Data Flow
User Query -> Intent Detection -> Repository Context Retrieval (Obsidian) -> LLM Processing -> Answer Strategy Formatting -> Response Output.