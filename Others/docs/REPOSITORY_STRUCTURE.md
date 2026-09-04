# Repository Structure

The project has been reorganized into a clear, modular layout avoiding circular dependencies and code duplication.

```text
Project Profolio/
├── Agents/       - Agent implementations (Portfolio, Search, etc.)
├── Core/         - Core framework components (LLM wrappers, Answer Engine)
├── Models/       - Pydantic and database schema models
├── Services/     - High-level business logic
├── Retrievers/   - Context logic (RepositoryContextManager)
├── Graph/        - Neo4j / Knowledge graph integrations
├── Utilities/    - Shared helper functions
├── Config/       - Settings and environment management
├── Prompts/      - Prompt templates (Markdown format)
├── Output/       - Generated reports and assets
├── Reports/      - Validation/Audit reports
├── Frontend/     - UI code
├── Backend/      - API servers (FastAPI)
├── Scripts/      - Automation (e.g., build_obsidian_index.py)
├── Tests/        - Test suites
└── Docs/         - Architecture and user documentation
```
