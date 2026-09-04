# Obsidian Knowledge Graph Guide

## Overview
To reduce API token usage and prevent the LLM from reading the entire repository for every request, we have integrated an automatic Obsidian Knowledge Vault.

## How It Works
1. **Generation:** Run `python Scripts/build_obsidian_index.py`.
2. **Parsing:** The script traverses the entire repository, reading `.py` and `.md` files.
3. **Extraction:** It extracts imports, functions, classes, and raw source code, converting them into Markdown files inside the `Vault/` directory.
4. **Linking:** It creates wiki-links between components (e.g., `[[Portfolio Agent]]`).
5. **Graph:** It builds Mermaid dependency graphs inside `Vault/index.md`.

## Context Retrieval
The `RepositoryContextManager` (located in `Core/retrievers/repository_context.py`) reads from the `Vault/` directory. When a user asks a question, it intelligently retrieves only the relevant markdown files (using keyword, module, function, or class lookups) and passes that limited context to the LLM.

**Benefits:**
- Dramatically reduced token costs.
- Faster response times.
- Better focused LLM reasoning.
