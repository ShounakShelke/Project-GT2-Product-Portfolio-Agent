# Informatics and Design Rationale

## Technology Choices

FastAPI gives typed async APIs and streaming responses. SQLAlchemy/Alembic support relational traceability. Qdrant supports future semantic retrieval. Pydantic enforces extraction and report contracts. Docker Compose gives a reproducible demo/runtime path.

## MVP Scope

The MVP intentionally covers Volvo Trucks, Scania, and Tata Motors Commercial Vehicles to prove the end-to-end architecture before expanding to all OEMs.

## Why This Is Not Just A Scraper

The system separates discovery, reading, extraction, validation, retrieval, reporting, and trust scoring. It stores reusable product knowledge and evidence-backed facts rather than returning one-off scraped text.

## Tradeoffs

Official seeded sources make demos robust when websites change or block requests. Live fetch remains available behind configuration. OpenAI is optional to keep the system runnable without secrets.

## Scalability

The OEM registry, canonical fact schema, repository layer, vector interface, and agent pipeline are designed for scheduled refresh jobs, multi-OEM expansion, and richer RAG workflows.
