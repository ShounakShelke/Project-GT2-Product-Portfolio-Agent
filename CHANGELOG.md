# DRAF Changelog

This changelog is updated for each implementation prompt so project status stays traceable.

## 2026-06-09 - Portfolio Generator And Provider Env Wiring

- Added ignored root `.env` support for Tavily, Firecrawl, Gemini, and Groq provider configuration.
- Extended backend settings so provider keys can be loaded from either the backend working directory or the project root.
- Added safe `/health` provider readiness metadata that reports configured/not-configured status without returning secret values.
- Replaced the right-side operations tracker in the frontend with a Portfolio Generator workspace.
- Updated left terminal coloring to distinguish search, discovery, extraction/validation, portfolio/report generation, and error states.
- Updated current project documentation to reflect the active UI, env configuration, API shape, and verification status.
- Added a DOCX implementation report for the requested tabular status format.

## 2026-06-09 - Separate DOCX Portfolio Generator And Score Removal

- Removed score-based reporting from the app, API report payload, frontend components, tests, and Markdown docs.
- Added `POST /portfolio/docx`, a separate backend endpoint that runs portfolio discovery/extraction and returns a Word document.
- Updated the Portfolio Generator so it no longer posts generated prompts into chatbot; it now shows document view/download actions after generation.
- Added Vahan Dashboard as a government source alongside official OEM evidence.
- Made chatbot answers more structural with Answer, Conclusion, and Sources sections.
- Updated the generated portfolio DOCX table to match the requested columns: image, name, application, price, payload, GVW, passengers, and range.
- Verified backend tests and frontend production build after the update.

## 2026-06-09 - Column CRUD And Provider-Backed Chatbot

- Replaced the static right-panel DOCX column list with column CRUD controls for adding, editing, and deleting report columns.
- Extended `POST /portfolio/docx` so custom column selections are sent from the UI and used in the generated Word report.
- Added live chatbot research support through Tavily and Firecrawl search, followed by Gemini synthesis with Groq fallback.
- Changed chatbot output structure to exactly `Answer`, `Conclusion`, and `Sources`.
- Enabled live provider use for normal app runs while keeping automated tests deterministic.

## 2026-06-09 - Shared System Log Channels

- Routed Portfolio Generator backend activity into the left `draf-system.log` terminal.
- Added log channels so chatbot and portfolio generator messages render as separate color groups.
- Kept the terminal LIVE indicator active while either chatbot research or portfolio DOCX generation is running.
- Added explicit stopped/error log lines for chatbot stream errors, chatbot request failures, and portfolio generation failures.
