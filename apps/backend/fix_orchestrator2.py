# -*- coding: utf-8 -*-
import re

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Normalize to LF for reliable matching
content = content.replace("\r\n", "\n").replace("\r", "\n")

# Find and replace the problematic generate_answer call block
# We identify it by its unique anchor lines
old_anchor_start = '            # Generate answer using live service but with Neo4j context'
old_anchor_end = '            return\n'

start_idx = content.find(old_anchor_start)
end_idx = content.find(old_anchor_end, start_idx) + len(old_anchor_end)

if start_idx == -1:
    print("ERROR: Could not find anchor start")
    exit(1)

old_chunk = content[start_idx:end_idx]
print(f"Found chunk ({len(old_chunk)} chars): {repr(old_chunk[:100])}")

new_chunk = '''            # Build clean context from graph results
            graph_context_lines = []
            for row in neo4j_results[:20]:
                node = row.get("n", row)
                props = dict(node.items()) if hasattr(node, "items") else (node if isinstance(node, dict) else {})
                if props:
                    graph_context_lines.append(
                        ", ".join(f"{k}: {v}" for k, v in props.items() if v is not None)
                    )
            graph_context = "\\n".join(graph_context_lines) or "No specific properties found."

            # Intent-aware LLM instruction
            query_lower = request.query.lower()
            if "compar" in query_lower or " vs " in query_lower or "versus" in query_lower:
                style_instruction = "Provide a structured side-by-side comparison table with specs, advantages, and a clear recommendation."
            elif "procur" in query_lower or "fleet" in query_lower or "buy" in query_lower:
                style_instruction = "Provide a procurement recommendation with fleet fit, key metrics, and risk assessment."
            elif "portfolio" in query_lower or "all model" in query_lower:
                style_instruction = "Provide a complete portfolio overview by segment with GVW, payload, powertrain, price, and use cases."
            elif "ev" in query_lower or "electric" in query_lower:
                style_instruction = "Provide EV-specific details: range, payload, charging specs, battery, and TCO."
            else:
                style_instruction = "Provide a detailed answer with key specs, applications, and strategic insights."

            llm_prompt = (
                f"You are a senior Commercial Vehicle Fleet Intelligence Analyst at Tata Motors Digital AI Labs.\\n"
                f"User asked: \\"{request.query}\\"\\n\\n"
                f"Verified data from Neo4j Knowledge Graph:\\n---\\n{graph_context}\\n---\\n\\n"
                f"{style_instruction}\\n"
                f"Format in Markdown with headers, bullet points, tables. "
                f"Use exact numbers from the data. Do not hallucinate. "
                f"End with a concise recommendation."
            )

            # Gemini first, Groq fallback
            live_answer = await self.live._gemini(llm_prompt)
            if not live_answer:
                yield log("Gemini unavailable, trying Groq fallback...", "warn")
                live_answer = await self.live._groq(llm_prompt)

            # Raw graph fallback if both LLMs fail
            if not live_answer:
                yield log("LLM unavailable - serving raw graph data", "warn")
                lines = [f"## {request.query}\\n", "### Knowledge Graph Results\\n"]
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

            report.answer = live_answer
            report.executiveSummary = live_answer[:500] if live_answer else ""
            yield log("LLM synthesis completed with Neo4j context", "ok")
            return\n'''

content = content[:start_idx] + new_chunk + content[end_idx:]

# Also fix the AgentReport construction - set answer and executiveSummary before the chunk we replaced
# We need to preserve the report construction. Let me check its position.
# The report object is constructed just before the old chunk.
# Re-read to update the report construction to use live_answer properly.
# Actually the report is constructed earlier and we append answer to it - let us keep that pattern.
# After our replacement, report.answer is set correctly.

with open(filepath, "w", encoding="utf-8") as f:
    f.write(content)

print("SUCCESS: orchestrator.py patched.")
