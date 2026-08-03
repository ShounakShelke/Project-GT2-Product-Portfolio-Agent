# Advanced Response Generation Framework

The Profolio Portfolio Intelligence Platform uses an advanced Response Generation Framework.

## Architecture & Flowchart

```mermaid
graph TD;
    A[User Query] --> B[IntentDetector];
    B --> C[QueryClassifier];
    C --> D[RepositoryContextManager];
    D --> E[AnswerStrategy Selection];
    E --> F[ResponseTemplateManager];
    F --> G[LLM Generation];
    G --> H[MarkdownFormatter];
    H --> I[QualityValidator];
    I --> J[Final Response];
```

## Decision Tree

- **Is the query asking to compare products?**
  - Yes: `ComparisonStrategy` -> `comparison.md`
- **Is the query asking about portfolio offerings?**
  - Yes: `PortfolioStrategy` -> `portfolio.md`
- **Is the query technical?**
  - Yes: `TechnicalStrategy` -> `technical.md`
- **Fallback:** `SimpleStrategy` -> `summary.md`

## Mode Comparison

### Portfolio_V1
- **Goal:** Fastest possible answer with minimum tokens.
- **Rules:** Max 150 words, bullets only, no tables.

### Portfolio_V1_MAX
- **Goal:** Structured quick answers.
- **Rules:** 250-450 words, simple tables.

### Portfolio_V2
- **Goal:** Professional answers.
- **Rules:** Executive Summary, professional formatting, 500-900 words.

### Portfolio_V2_MAX
- **Goal:** Premium report generation.
- **Rules:** Executive Summary, SWOT, Detailed tables, 1000+ words.

## Performance & Latency
- V1: < 1000 tokens, < 1 second latency.
- V2_MAX: > 5000 tokens, 5-10 seconds latency depending on LLM response stream speed.

This robust pipeline ensures every answer feels like it comes from a customized AI assistant depending on the requested mode.
