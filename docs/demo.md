# Demo Walkthrough

## One-Click Demo

Double-click:

```text
run-mac26i.bat
```

Open:

```text
http://127.0.0.1:5173
```

Backend:

```text
http://127.0.0.1:8000
```

## Demo Queries

- Tell me everything about Volvo FM Electric.
- What are the key specifications of Tata Signa 5530.S?
- Show all electric trucks offered by Volvo.
- What products does Scania currently offer?
- Compare Volvo FM Electric and Scania 45R Electric.
- Which truck has the highest battery capacity among all discovered electric trucks?
- Recommend an electric truck for urban logistics operations and explain why.
- Analyze Volvo's electric truck strategy and competitive positioning.
- What sources were used to generate the Volvo FM Electric report?
- Why is the Volvo FM Electric report marked as Trusted?

## Bonus Evaluator Queries

- Compare Tata electric trucks with Volvo electric trucks.
- Which product has the most complete specification data?
- Show all products discovered from official OEM sources.
- What information is currently unavailable from verified sources for Volvo FM Electric?
- Show supporting evidence for the battery capacity of Scania 45R Electric.
- Summarize the strengths and weaknesses of Volvo's electric truck portfolio.
- Compare the sustainability positioning of Volvo and Scania.
- Generate an executive summary of all discovered electric trucks.

## Expected Answer Behavior

The answer body should be clean, data-first, and dynamic.

- Simple specification questions may return a short answer of up to 4-5 sentences.
- Broad product, strategy, recommendation, or comparison questions may return longer outputs.
- Tables, bullets, paragraphs, and mixed layouts are acceptable.
- The agent should choose the format that best fits the question.
- The agent must not repeat the same answer block.
- The agent must not invent missing values.

Comparison example:

```markdown
| Specification | Volvo FM Electric | Scania 45R Electric |
|---|---|---|
| Powertrain | Battery electric | Battery electric |
| Battery Capacity | 360-540 kWh, 4-6 batteries | Up to 560 kWh usable capacity |
```

Single-product example:

```markdown
- Model: Volvo FM Electric
- OEM: Volvo Trucks
- Battery Capacity: 360-540 kWh, 4-6 batteries
- Range: Up to 470 km
```

Missing-data example:

```text
That information was not found in the verified sources reviewed.
```

## What To Look For

- Pipeline status advances slowly enough to see the backend working.
- Source console continues across multiple queries.
- New answers scroll into view automatically.
- Comparison answers render as tables.
- Sources are clickable.
- Trustability shows score, evidence count, official sources, missing information, conflicts, status, and badge.
- Out-of-scope questions do not return fake Tata/Volvo/Scania answers.

## Judge Checklist

- Official sources only.
- Dynamic answer length based on query complexity.
- Short factual answers stay concise.
- Complex answers can be long and structured.
- No robotic answer-body meta-commentary.
- No repeated duplicate blocks.
- No long unavailable explanations unless the user explicitly asks why data is missing.
- Missing values use `That information was not found in the verified sources reviewed.`
- Comparisons are tables.
- Frontend uses backend-generated reports.
- Backend can run without OpenAI.
- High-accuracy RAG pipeline exists for PDF-first ingestion and hybrid retrieval.
