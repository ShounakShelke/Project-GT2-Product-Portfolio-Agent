# Rules.md

**Path:** `knowledge\AI\Rules.md`

---
title: "Development Rules"
created: 2026-07-20
tags: [rules, guidelines, conventions]
related: [CodingStandards, DevelopmentGuide]
---

# ⚠️ Development Rules

## Golden Rules

1. **Never delete files** — Move to `archive/` instead
2. **Never modify production code for documentation** — This vault documents, doesn't change
3. **Always update documentation** when changing code
4. **Always use Conventional Commits**
5. **Always run tests before pushing**

## Code Rules

### Python
- Always use async/await for I/O operations
- Always type-hint function signatures
- Never use bare `except:` — catch specific exceptions
- Never use `print()` in production code — use `logger`
- Keep functions under 100 lines where possible
- Use dataclasses or Pydantic models for data containers

### TypeScript/React
- Always use TypeScript (no `any` unless absolutely necessary)
- Use `strict` mode in tsconfig
- Never mutate state directly — use immutability helpers
- Keep components focused on a single responsibility
- Use TailwindCSS for styling, not inline styles

### Database
- Never run raw SQL against production databases
- Use SQLAlchemy ORM for SQLite operations
- Use parameterized Cypher queries for Neo4j
- Always add indexes for query performance

## Testing Rules

- All API endpoints must have test coverage
- All agents must have unit tests
- Test async functions with `pytest-asyncio`
- Minimum 80% code coverage for core modules

## Documentation Rules

- Every major module needs a markdown document in `knowledge/`
- Every document must have YAML frontmatter
- Every document must use wiki-links to related documents
- Every document must have a clear purpose statement
- Update documentation within the same PR as code changes

## Archive Policy

- Files are never deleted outright — moved to `archive/`
- Archive organization: `archive/category/`
- See `docs/archive_manifest.md` for inventory
- Archived files can be restored by moving back to original path

## Related Documents

- [[knowledge/AI/CodingStandards|Coding Standards]]
- [[knowledge/AI/DevelopmentGuide|Development Guide]]
- [[knowledge/AI/ProjectGlossary|Project Glossary]]

