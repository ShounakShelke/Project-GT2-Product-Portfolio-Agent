# Research Strategy

## OEM Discovery

The MVP starts with official source registries for Volvo Trucks, Scania, and Tata Motors Commercial Vehicles. Future expansion adds sitemap parsing, official PDF discovery, and OEM-domain search APIs.

## Extraction Methodology

Official HTML/PDF text is normalized into canonical facts. OpenAI structured extraction can be enabled, but deterministic extraction supports required demo queries without keys.

## Validation Methodology

Every accepted fact keeps value, source URL, confidence, evidence text, and verification status. Unsupported values become `REJECT` instead of guessed.

## RAG Strategy

Official product descriptions, brochure content, and specification text are indexed for semantic retrieval. The interface can swap deterministic vectors for Qdrant-hosted OpenAI embeddings.

## Future OEM Expansion

Add new manufacturers by registering official domains, seed pages, sitemap policies, product aliases, extraction hints, and validation rules.
