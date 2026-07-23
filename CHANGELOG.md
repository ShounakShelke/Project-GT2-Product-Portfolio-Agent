# Changelog

All notable changes to the GT2 Portfolio Project will be documented in this file.

## [Unreleased] - 2026-07-21
### Added
- Complete folder restructuring (`Agents`, `Core`, `Models`, etc.).
- Obsidian Knowledge Graph generation via `scripts/build_obsidian_index.py`.
- Smart Context Retrieval (`RepositoryContextManager`) to optimize tokens.
- Answer Generation Engine (`AnswerFormatter`, `ResponseBuilder`, `AnswerStrategy`).
- Portfolio Modes (`Portfolio_V1`, `Portfolio_V1_MAX`, `Portfolio_V2`, `Portfolio_V2_MAX`).
- Output templates in `Prompts/templates/`.
- Comprehensive documentation (`ARCHITECTURE.md`, `OBSIDIAN_GUIDE.md`, etc.).

### Changed
- Centralized LLM management.
- Improved context passing by using localized markdown parsing instead of full repo.

### Improved
- Significantly reduced token cost through Obsidian knowledge indexing and intelligent retrieval.
- Cleaner repository architecture.

### Fixed
- Circular dependencies mitigated by separating business logic from models and core retrievers.

### Migration Notes
- All existing logic should be moved into the new folder structure. Backwards compatibility is maintained at the API boundary, but internal imports will need updates.
