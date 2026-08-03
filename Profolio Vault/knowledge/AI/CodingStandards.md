# CodingStandards.md

**Path:** `knowledge\AI\CodingStandards.md`

---
title: "Coding Standards"
created: 2026-07-20
tags: [standards, conventions, best-practices]
related: [Rules, DevelopmentGuide]
---

# 📐 Coding Standards

## Python (Backend)

### Naming Conventions
| Type | Convention | Example |
|------|-----------|---------|
| Modules | `snake_case.py` | `portfolio_intelligence.py` |
| Classes | `PascalCase` | `ResearchAgent`, `GraphService` |
| Functions | `snake_case` | `get_session()`, `run_ingestion()` |
| Constants | `UPPER_SNAKE_CASE` | `MODEL_CODE_RE` |
| Private | `_prefix` | `_exact_model_hits()` |

### Code Quality
- Line length: 100 characters (enforced by Ruff)
- Type hints: Required for all function signatures
- Async: Use `async/await` for I/O operations
- Docstrings: Required for public classes and methods
- Error handling: Use specific exceptions, not bare `except:`
- Logging: Use `logger` from `logging` module, not `print()`

### Imports Order
1. Standard library
2. Third-party libraries
3. Local application modules

### Testing
- Use `pytest` and `pytest-asyncio`
- Test files in `tests/` directory
- Test functions prefixed with `test_`
- Async tests use `async def` with `@pytest.mark.asyncio`

## TypeScript/React (Frontend)

### Naming Conventions
| Type | Convention | Example |
|------|-----------|---------|
| Files | `PascalCase.tsx` or `kebab-case.ts` | `Hero.tsx`, `workspace-context.tsx` |
| Components | `PascalCase` | `ChatWindow`, `ModelSelector` |
| Functions | `camelCase` | `formatResponse()`, `useChatStore()` |
| Hooks | `use` prefix | `useMobile()`, `useChatStore()` |
| Types/Interfaces | `PascalCase` | `WorkspaceContext`, `ChatMessage` |
| Constants | `UPPER_SNAKE_CASE` | `DEFAULT_SETTINGS` |

### Component Structure
- One component per file (except small related components)
- Props interface defined at top of file or imported
- Use functional components with hooks
- Avoid class components

### State Management
- Use `workspace-context.tsx` for global state (messages, streaming)
- Use TanStack Query for server state
- Use local `useState` for component-specific state

### Styling
- Use TailwindCSS utility classes
- Use `cn()` utility for conditional classes
- Follow shadcn/ui component patterns

## Database

### SQLite
- Table names: `snake_case` (plural)
- Primary keys: UUID strings
- Foreign keys: Use `ForeignKey` constraints
- Indexes: Add indexes for frequently queried columns

### Neo4j
- Node labels: `PascalCase` (e.g., `OEM`, `Product`, `Category`)
- Relationship types: `UPPER_SNAKE_CASE` (e.g., `MAKES`, `COMPETES_WITH`)
- Node properties: `snake_case`

## Git

### Commit Messages
- Use Conventional Commits format:
  - `feat:` — New feature
  - `fix:` — Bug fix
  - `docs:` — Documentation
  - `refactor:` — Code refactoring
  - `test:` — Testing
  - `chore:` — Maintenance
- Example: `feat: add OEM image scraping`

### Branch Strategy
- Feature branches from `develop`: `feature/your-feature`
- Bugfix branches: `fix/issue-description`
- Release branches: `release/v1.0.0`

## Related Documents

- [[knowledge/AI/Rules|Rules]]
- [[knowledge/AI/DevelopmentGuide|Development Guide]]
- [[knowledge/AI/ProjectGlossary|Project Glossary]]

