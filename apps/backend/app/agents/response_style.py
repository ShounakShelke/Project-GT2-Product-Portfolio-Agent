from app.schemas.enums import QueryType, ResponseStyleType
from app.schemas.research import ExtractedProduct, QueryPlan, ResponseStyle

# ────────────────────────────────────────────────────────────────────────────
# SHARED RULES injected into every system_instruction
# ────────────────────────────────────────────────────────────────────────────
_GFM_RULES = """
STRICT OUTPUT RULES — FOLLOW WITHOUT EXCEPTION:
- Output valid GitHub Flavored Markdown only.
- Use ## and ### for section headings. Never use plain text as a heading.
- Bullet lists: ALWAYS use "- item" syntax. NEVER output isolated bullet characters.
- Tables: ALWAYS use "| Col | Col |" format with "|---|---|" separator.
- NEVER output "label:", "a:", "N/A (not verified)", or raw internal field names.
- NEVER output raw JSON or database field identifiers.
- Scores must be 0–100 only. NEVER output values like 8400%.
- Hide empty fields. If a value is unknown, omit the row entirely.
- For comparisons: ALWAYS include BOTH products. Never answer with only one vehicle.
- Sources: render as "## Sources" + "- Source Title" list. No symbols like checkmarks.
- No repeated information. Merge duplicate facts into one concise statement.
"""


class ResponseStyleAgent:
    """Classifies queries and assigns the appropriate dynamic response style."""

    def classify(self, plan: QueryPlan, products: list[ExtractedProduct]) -> ResponseStyle:
        style_type = self._determine_type(plan, products)

        if style_type == ResponseStyleType.FACT_QUERY:
            return self._fact_query_style()
        elif style_type == ResponseStyleType.PRODUCT_QUERY:
            return self._product_query_style()
        elif style_type == ResponseStyleType.COMPARISON_QUERY:
            return self._comparison_query_style()
        elif style_type == ResponseStyleType.PROCUREMENT_QUERY:
            return self._procurement_query_style()
        elif style_type == ResponseStyleType.FLEET_PLANNING_QUERY:
            return self._fleet_planning_query_style()
        elif style_type == ResponseStyleType.OEM_STRATEGY_QUERY:
            return self._oem_strategy_query_style()
        elif style_type == ResponseStyleType.MARKET_RESEARCH_QUERY:
            return self._market_research_query_style()
        elif style_type == ResponseStyleType.PORTFOLIO_QUERY:
            return self._portfolio_query_style()
        elif style_type == ResponseStyleType.TECHNICAL_DEEP_DIVE:
            return self._technical_deep_dive_style()
        else:
            return self._general_qa_style()

    def _determine_type(
        self, plan: QueryPlan, products: list[ExtractedProduct]
    ) -> ResponseStyleType:
        q = plan.query.lower()
        query_type = plan.query_type
        facets = plan.intent_facets

        if "portfolio" in facets or "generate portfolio" in q or "all products" in q:
            return ResponseStyleType.PORTFOLIO_QUERY

        if query_type == QueryType.SPECIFICATION_QUERY or any(
            term in q for term in ("what is", "how much", "specs of", "specification")
        ):
            return ResponseStyleType.FACT_QUERY

        if query_type == QueryType.PRODUCT_COMPARISON or any(
            term in q for term in ("compare", "vs", "versus")
        ):
            return ResponseStyleType.COMPARISON_QUERY

        if any(term in q for term in ("recommend", "which truck", "should i buy", "procurement")):
            return ResponseStyleType.PROCUREMENT_QUERY

        if any(
            term in q
            for term in ("fleet", "100 trucks", "duty cycle", "deployment", "logistics company")
        ):
            return ResponseStyleType.FLEET_PLANNING_QUERY

        if query_type == QueryType.MANUFACTURER_QUERY and any(
            term in q for term in ("strategy", "analyze", "position")
        ):
            return ResponseStyleType.OEM_STRATEGY_QUERY

        if any(term in q for term in ("market", "leading oem", "industry", "segment")):
            return ResponseStyleType.MARKET_RESEARCH_QUERY

        if any(
            term in q for term in ("engine", "transmission", "technical", "architecture", "explain")
        ):
            return ResponseStyleType.TECHNICAL_DEEP_DIVE

        if query_type == QueryType.PRODUCT_DETAIL or any(
            term in q for term in ("tell me about", "overview")
        ):
            return ResponseStyleType.PRODUCT_QUERY

        return ResponseStyleType.GENERAL_QA

    # ── Portfolio_V1 — Ultra-fast, 100–200 words ─────────────────────────────
    def _fact_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FACT_QUERY,
            sections=[],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=["Executive Summary", "Risk Analysis", "Decision Matrix", "SWOT"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1 — FAST ANSWER MODE"
                + "\nTarget: 100–200 words total. Stop when done. Do not pad."
                + "\n\nMandatory structure:"
                + "\n1. `# [Vehicle Name]` — title only"
                + "\n2. One compact spec table: `| Spec | Value |` — 4–6 rows, skip empty rows"
                + "\n3. `## Key Points` — exactly 3–5 bullet points using `- ` syntax"
                + "\n4. `## Recommendation` — one sentence only"
                + "\n\nDo NOT include: Executive Summary, Comparison, SWOT, long paragraphs."
            ),
        )

    # ── Portfolio_V1_MAX — Structured, 250–450 words ──────────────────────────
    def _product_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PRODUCT_QUERY,
            sections=["Overview", "Key specifications", "Applications", "Advantages", "Conclusion"],
            tone="informative",
            use_tables=True,
            use_narrative=False,
            avoid_sections=["SWOT", "Decision Matrix"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1_MAX — STRUCTURED PRODUCT MODE"
                + "\nTarget: 250–450 words."
                + "\n\nMandatory structure:"
                + "\n1. `# [Vehicle Name]`"
                + "\n2. `## Executive Summary` — 2–3 sentences"
                + "\n3. `## Specifications` — Markdown table `| Spec | Value |`, skip empty rows"
                + "\n4. `## Key Findings` — 6–10 bullets using `- ` syntax"
                + "\n5. `## Advantages` — 3–5 bullets"
                + "\n6. `## Limitations` — 2–4 bullets"
                + "\n7. `## Recommendation` — 2–3 sentences"
                + "\n8. `## Sources` — bullet list of source titles"
            ),
        )

    # ── Portfolio_V1_MAX — Comparison, 250–450 words ──────────────────────────
    def _comparison_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.COMPARISON_QUERY,
            sections=[
                "Executive Summary",
                "Specification Comparison",
                "Advantages",
                "Limitations",
                "Recommendation",
            ],
            tone="analytical",
            use_tables=True,
            use_narrative=False,
            avoid_sections=["SWOT", "Risk Matrix"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1_MAX — COMPARISON MODE"
                + "\nTarget: 250–450 words. BOTH vehicles MUST appear."
                + "\nIf data for one vehicle is missing, explicitly state: "
                + "'Data for [Vehicle] is unavailable in the current evidence set.'"
                + "\n\nMandatory structure:"
                + "\n1. `# [Vehicle A] vs [Vehicle B]`"
                + "\n2. `## Executive Summary` — 2 sentences positioning each vehicle"
                + "\n3. `## Specification Comparison`"
                + "\n   `| Specification | [Vehicle A] | [Vehicle B] | Winner |`"
                + "\n   Skip rows where BOTH values are unknown."
                + "\n4. `## Advantages`"
                + "\n   `### [Vehicle A]` — 3 bullets"
                + "\n   `### [Vehicle B]` — 3 bullets"
                + "\n5. `## Limitations`"
                + "\n   `### [Vehicle A]` — 2 bullets"
                + "\n   `### [Vehicle B]` — 2 bullets"
                + "\n6. `## Recommendation` — which vehicle for which use case"
                + "\n7. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V2 — Procurement, 600–900 words ─────────────────────────────
    def _procurement_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PROCUREMENT_QUERY,
            sections=[
                "Executive Summary",
                "Operational Analysis",
                "Commercial Analysis",
                "Risk Assessment",
                "Recommendation",
                "Decision Matrix",
            ],
            tone="consultant",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V2 — PROFESSIONAL PROCUREMENT MODE"
                + "\nTarget: 600–900 words. Professional industry-grade formatting."
                + "\n\nMandatory structure:"
                + "\n1. `# [Title]`"
                + "\n2. `## Executive Summary` — 3–4 sentences"
                + "\n3. `## Specification Table` — `| Spec | Value |` table"
                + "\n4. `## Operational Analysis` — paragraph + 4–6 bullets"
                + "\n5. `## Commercial Analysis` — paragraph + 4–6 bullets"
                + "\n6. `## Risk Assessment` — 3–5 bullet points"
                + "\n7. `## Recommendation` — clear decision with justification"
                + "\n8. `## Decision Matrix` — `| Scenario | Recommended Vehicle |` table"
                + "\n9. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V2 — Fleet Planning, 600–900 words ──────────────────────────
    def _fleet_planning_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.FLEET_PLANNING_QUERY,
            sections=[
                "Executive Summary",
                "Requirements Analysis",
                "Vehicle Options",
                "Operational Fit",
                "Recommendation",
            ],
            tone="consultant",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V2 — FLEET PLANNING MODE"
                + "\nTarget: 600–900 words."
                + "\n\nMandatory structure:"
                + "\n1. `# Fleet Planning: [Query Subject]`"
                + "\n2. `## Executive Summary` — 3–4 sentences"
                + "\n3. `## Requirements Analysis` — 4–6 bullets"
                + "\n4. `## Vehicle Options` — table: `| Vehicle | Payload | Range | Use Case |`"
                + "\n5. `## Operational Fit` — analysis per vehicle with bullets"
                + "\n6. `## Recommendation` — with justification"
                + "\n7. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V2_MAX — OEM Strategy, 1200–2000 words ─────────────────────
    def _oem_strategy_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.OEM_STRATEGY_QUERY,
            sections=[
                "Executive Summary",
                "Portfolio Overview",
                "Market Positioning",
                "SWOT Analysis",
                "Future Outlook",
                "Conclusion",
            ],
            tone="analytical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V2_MAX — OEM STRATEGY REPORT"
                + "\nTarget: 1200–2000 words. Research-grade consulting report."
                + "\n\nMandatory structure:"
                + "\n1. `# OEM Intelligence Report: [OEM Name]`"
                + "\n2. `## Executive Summary` — 4–5 sentences"
                + "\n3. `## Portfolio Overview` — product family table"
                + "\n4. `## Market Positioning` — analysis + positioning table"
                + "\n5. `## SWOT Analysis`"
                + "\n   `### Strengths` — bullets"
                + "\n   `### Weaknesses` — bullets"
                + "\n   `### Opportunities` — bullets"
                + "\n   `### Threats` — bullets"
                + "\n6. `## Electrification Strategy` — paragraph + bullets"
                + "\n7. `## Future Outlook` — forward-looking analysis"
                + "\n8. `## Conclusion` — strategic assessment"
                + "\n9. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V2 — Market Research, 600–900 words ────────────────────────
    def _market_research_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.MARKET_RESEARCH_QUERY,
            sections=[
                "Executive Summary",
                "Industry Overview",
                "OEM Comparison",
                "Market Trends",
                "Future Outlook",
                "Conclusion",
            ],
            tone="analytical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V2 — MARKET RESEARCH MODE"
                + "\nTarget: 600–900 words."
                + "\n\nMandatory structure:"
                + "\n1. `# [Market Title]`"
                + "\n2. `## Executive Summary` — 3–4 sentences"
                + "\n3. `## Industry Overview` — paragraph + 4–6 bullets"
                + "\n4. `## OEM Comparison` — `| OEM | Segment | Strength | Market Share |` table"
                + "\n5. `## Market Trends` — 5–7 numbered list items"
                + "\n6. `## Future Outlook` — 3–4 sentences"
                + "\n7. `## Conclusion` — market assessment"
                + "\n8. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V2_MAX — Full Portfolio, 1200–2500 words ───────────────────
    def _portfolio_query_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.PORTFOLIO_QUERY,
            sections=[
                "Executive Summary",
                "Portfolio Overview",
                "Categories",
                "Fleet Suitability",
                "Procurement Recommendation",
                "Sources",
            ],
            tone="informative",
            use_tables=True,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V2_MAX — FULL PORTFOLIO REPORT"
                + "\nTarget: 1200–2500 words. Professional consulting-grade output."
                + "\n\nMandatory structure:"
                + "\n1. `# [OEM] Product Portfolio — Intelligence Report`"
                + "\n2. `## Executive Summary` — 4–5 sentences"
                + "\n3. `## Portfolio Overview` — `| Category | Count | Key Models |` table"
                + "\n4. For each product category:"
                + "\n   `### [Category Name]`"
                + "\n   `#### Specifications` — `| Model | Payload | GVW | Range | Powertrain |` table"
                + "\n   `#### Key Observations` — 3–5 bullets"
                + "\n5. `## Fleet Suitability` — `| Use Case | Recommended Model |` table"
                + "\n6. `## Future Outlook` — paragraph"
                + "\n7. `## Procurement Recommendation` — clear guidance"
                + "\n8. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V1_MAX — Technical, 250–450 words ───────────────────────────
    def _technical_deep_dive_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.TECHNICAL_DEEP_DIVE,
            sections=[
                "Technical Overview",
                "Engineering Details",
                "Performance",
                "Applications",
                "Conclusion",
            ],
            tone="technical",
            use_tables=True,
            use_narrative=True,
            avoid_sections=["Executive Summary", "Procurement Intelligence", "Decision Matrix"],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1_MAX — TECHNICAL DEEP DIVE MODE"
                + "\nTarget: 250–450 words."
                + "\n\nMandatory structure:"
                + "\n1. `# Technical Analysis: [Topic]`"
                + "\n2. `## Technical Overview` — 2–3 sentences"
                + "\n3. `## Engineering Details` — spec table `| Parameter | Value |`"
                + "\n4. `## Performance Implications` — 4–6 bullets"
                + "\n5. `## Applications` — 3–4 bullets"
                + "\n6. `## Conclusion` — engineering verdict in 1–2 sentences"
                + "\n7. `## Sources` — bullet list"
            ),
        )

    # ── Portfolio_V1 — General QA, 100–200 words ──────────────────────────────
    def _general_qa_style(self) -> ResponseStyle:
        return ResponseStyle(
            style_type=ResponseStyleType.GENERAL_QA,
            sections=[],
            tone="conversational",
            use_tables=False,
            use_narrative=True,
            avoid_sections=[],
            system_instruction=(
                _GFM_RULES
                + "\n## Portfolio_V1 — GENERAL QA MODE"
                + "\nTarget: 100–200 words."
                + "\n\nMandatory structure:"
                + "\n1. `# [Topic]`"
                + "\n2. Answer in 3–5 bullets using `- ` syntax"
                + "\n3. End with `## Recommendation` — one sentence"
                + "\n\nDo NOT include: Executive Summary, SWOT, Decision Matrix, long paragraphs."
            ),
        )
