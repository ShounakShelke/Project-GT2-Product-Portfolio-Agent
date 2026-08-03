import re

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

old_block = '''        if neo4j_results:
            yield log(
                f"Found {len(neo4j_results)} matching entities in Neo4j. Bypassing web search.",
                "ok",
            )
            plan.required_sections = ["standard"]
            # Proceed directly to final answer generation using Neo4j data

            # \u2500\u2500 Stage 16: Final Answer Generation \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
            yield log("Generating final consultant-grade answer from Neo4j\u2026")
            yield {"type": "step", "payload": {"activeStep": 16}}
            await pause()

            # Construct a dummy report to hold the answer
            report = AgentReport(
                query=request.query,
                answer="",
                sources=[],
                trustScore=95,
                executiveSummary="",
                retrievalDiagnostics=RetrievalDiagnostics(
                    structuredResultsFound=0,
                    exactResultsFound=0,
                    vectorResultsFound=0,
                    graphResultsFound=len(neo4j_results),
                    sourceCount=0,
                    productCount=len(neo4j_results),
                ),
            )

            # Generate answer using live service but with Neo4j context
            # We mock \'products\' with the neo4j results for the LLM
            live_answer = await self.live.generate_answer(
                plan.query,
                report.answer,
                [],  # documents
                neo4j_results,  # products (from neo4j)
                report.sources,
                competitive_benchmarks=[],
                procurement_assessments=[],
                risk_assessments=[],
                decision_summaries=[],
                response_style=self.style_agent.classify(plan, neo4j_results),
            )
            if live_answer:
                report.answer = live_answer
                report.executiveSummary = live_answer
                yield log("LLM synthesis completed with Neo4j context", "ok")

            report.metrics.latencyMs = int((time.perf_counter() - start_time) * 1000)
            report.metrics.llmTokens = len(report.answer) // 4
            report.metrics.graphTokens = sum(len(str(r)) for r in neo4j_results) // 4

            yield {"type": "report", "payload": report.model_dump(mode="json")}
            return'''

new_block = '''        if neo4j_results:
            yield log(
                f"Found {len(neo4j_results)} matching entities in Neo4j. Bypassing web search.",
                "ok",
            )
            plan.required_sections = ["standard"]

            # \u2500\u2500 Stage 16: Final Answer Generation (Neo4j fast-path) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500
            yield log("Generating final consultant-grade answer from Neo4j\u2026")
            yield {"type": "step", "payload": {"activeStep": 16}}
            await pause()

            # Build clean context from graph results
            graph_context_lines = []
            for row in neo4j_results[:20]:
                node = row.get("n", row)
                if hasattr(node, "items"):
                    props = dict(node.items())
                else:
                    props = node if isinstance(node, dict) else {}
                if props:
                    graph_context_lines.append(
                        ", ".join(f"{k}: {v}" for k, v in props.items() if v is not None)
                    )
            graph_context = "\\n".join(graph_context_lines) or "No specific properties found."

            # Intent-aware instruction
            query_lower = request.query.lower()
            if "compar" in query_lower or "vs" in query_lower or "versus" in query_lower:
                style_instruction = "Provide a structured side-by-side comparison table with specifications, advantages/disadvantages, and a clear recommendation."
            elif "procur" in query_lower or "fleet" in query_lower or "buy" in query_lower:
                style_instruction = "Provide a procurement recommendation with fleet fit score, key metrics, total cost of ownership, and risk assessment."
            elif "portfolio" in query_lower or "all model" in query_lower or "range" in query_lower:
                style_instruction = "Provide a complete portfolio overview organized by segment with GVW, payload, powertrain, price, and use cases."
            elif "ev" in query_lower or "electric" in query_lower:
                style_instruction = "Provide EV-specific details: range, payload, charging specs, battery, and TCO analysis."
            else:
                style_instruction = "Provide a detailed, structured answer with key specifications, applications, and strategic insights."

            llm_prompt = (
                f"You are a senior Commercial Vehicle Fleet Intelligence Analyst at Tata Motors Digital AI Labs.\\n"
                f"The user asked: \\"{request.query}\\"\\n\\n"
                f"Here is verified data retrieved from the Neo4j Knowledge Graph:\\n"
                f"---\\n{graph_context}\\n---\\n\\n"
                f"{style_instruction}\\n"
                f"Format in clean Markdown with headers, bullet points, and tables where relevant. "
                f"Use exact numbers from the data. Do not hallucinate missing specs. "
                f"End with a concise summary or strategic recommendation."
            )

            # Try Gemini first, then Groq fallback
            live_answer = await self.live._gemini(llm_prompt)
            if not live_answer:
                yield log("Gemini unavailable — trying Groq fallback\u2026", "warn")
                live_answer = await self.live._groq(llm_prompt)

            # If both LLMs fail, serve raw graph data as structured text
            if not live_answer:
                yield log("LLM unavailable \u2014 serving raw graph data as structured answer", "warn")
                lines = [f"## {request.query}\\n", "### Entities found in Knowledge Graph\\n"]
                for row in neo4j_results[:15]:
                    node = row.get("n", row)
                    props = dict(node.items()) if hasattr(node, "items") else (node if isinstance(node, dict) else {})
                    if props:
                        name = props.get("name") or props.get("model_name") or "Entity"
                        lines.append(f"**{name}**")
                        for k, v in props.items():
                            if v and k not in ("name", "model_name"):
                                lines.append(f"  - {k}: {v}")
                        lines.append("")
                live_answer = "\\n".join(lines)

            report = AgentReport(
                query=request.query,
                answer=live_answer,
                executiveSummary=live_answer[:500] if live_answer else "",
                sources=[],
                trustScore=95,
                retrievalDiagnostics=RetrievalDiagnostics(
                    structuredResultsFound=0,
                    exactResultsFound=0,
                    vectorResultsFound=0,
                    graphResultsFound=len(neo4j_results),
                    sourceCount=0,
                    productCount=len(neo4j_results),
                ),
            )
            yield log("LLM synthesis completed with Neo4j context", "ok")
            report.metrics.latencyMs = int((time.perf_counter() - start_time) * 1000)
            report.metrics.llmTokens = len(report.answer) // 4
            report.metrics.graphTokens = sum(len(str(r)) for r in neo4j_results) // 4
            yield {"type": "report", "payload": report.model_dump(mode="json")}
            return'''

# Normalize line endings for matching
content_norm = content.replace('\r\n', '\n').replace('\r', '\n')
old_block_norm = old_block.replace('\r\n', '\n').replace('\r', '\n')

if old_block_norm in content_norm:
    content_norm = content_norm.replace(old_block_norm, new_block, 1)
    with open(filepath, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(content_norm.replace('\n', '\r\n'))
    print("SUCCESS: Fast-path block replaced.")
else:
    print("ERROR: Could not find target block. Check encoding/whitespace.")
    # Debug: show a snippet
    idx = content_norm.find("if neo4j_results:")
    print(f"Found 'if neo4j_results:' at index: {idx}")
    print(repr(content_norm[idx:idx+200]))
