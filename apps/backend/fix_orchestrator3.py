import os

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Normalize line endings
content = content.replace("\r\n", "\n").replace("\r", "\n")

# Find the Neo4j query block
search_str = '        # Fast path: Neo4j Cypher query\n        cypher_query = """\n        MATCH (n)\n        WHERE toLower(n.name) CONTAINS toLower($query) OR toLower(n.model_name) CONTAINS toLower($query)\n        RETURN n\n        LIMIT 20\n        """'
if search_str not in content:
    print("Could not find the Neo4j query block!")
else:
    print("Found Neo4j query block.")

# We also need to add imports: get_cypher_template
import_str = "from app.core.cypher_templates import get_cypher_template\n"
if import_str not in content:
    content = import_str + content

new_neo4j_block = '''        # Fast path: Pre-saved intent-based Neo4j Cypher query
        cypher_query = get_cypher_template(plan.query_type)
        if not cypher_query:
            cypher_query = """
            MATCH (n)
            WHERE toLower(n.name) CONTAINS toLower($query) OR toLower(n.model_name) CONTAINS toLower($query)
            RETURN n
            LIMIT 20
            """'''
content = content.replace(search_str, new_neo4j_block, 1)


# Find the template loading logic block we wrote previously
style_instruction_start = '            # Intent-aware LLM instruction'
style_instruction_end = '            llm_prompt = ('

start_idx = content.find(style_instruction_start)
end_idx = content.find(style_instruction_end, start_idx)

if start_idx == -1:
    print("Could not find style instruction block!")
else:
    print("Found style instruction block.")
    
    new_style_block = '''            # Load Intent-aware Markdown Template
            template_name = plan.query_type.value if hasattr(plan.query_type, 'value') else str(plan.query_type)
            template_path = os.path.join("app", "templates", f"{template_name}.md")
            if not os.path.exists(template_path):
                template_path = os.path.join("app", "templates", "DEFAULT.md")
                
            try:
                with open(template_path, "r", encoding="utf-8") as f:
                    style_instruction = f.read()
            except Exception:
                style_instruction = "Provide a detailed answer with key specs, applications, and strategic insights."

'''
    content = content[:start_idx] + new_style_block + content[end_idx:]


# Also, let's inject custom cypher generation if the first cypher fails to find data
# We find:
#         if neo4j_results:
#             yield log(

# And replace it with a block that generates custom cypher if neo4j_results is empty
custom_cypher_inject = '''        if not neo4j_results:
            yield log("Predefined Cypher returned no results. Generating custom Cypher query via LLM...", "warn")
            schema_prompt = (
                "You are an expert Neo4j Cypher developer. "
                "The database has Nodes: Product, OEM, Specification. "
                f"Generate a read-only Cypher query to answer: '{request.query}'. "
                "Only output the raw Cypher query, nothing else."
            )
            custom_cypher = await self.live._gemini(schema_prompt)
            if custom_cypher:
                # Clean up markdown formatting if any
                custom_cypher = custom_cypher.replace("```cypher", "").replace("```", "").strip()
                yield log(f"Executing custom Cypher: {custom_cypher[:50]}...", "ok")
                try:
                    neo4j_results = await self.graph_db.execute_cypher(custom_cypher)
                except Exception as e:
                    yield log(f"Custom Cypher failed: {e}", "warn")
                    neo4j_results = []

        if neo4j_results:
            yield log('''

content = content.replace('        if neo4j_results:\n            yield log(', custom_cypher_inject, 1)

with open(filepath, "w", encoding="utf-8", newline="\n") as f:
    f.write(content)

print("Successfully updated orchestrator.py for Cypher templates and Markdown templates.")
