import os
import re

filepath = r"c:\Users\HP\Desktop\Tata Motors Digital AI Labs\Project GT2\apps\backend\app\agents\orchestrator.py"
with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Normalize to LF
content = content.replace("\r\n", "\n").replace("\r", "\n")

old_func = '''    def _load_intent_template(self, plan: QueryPlan) -> str:
        template_map = {
            QueryType.PRODUCT_COMPARISON: "comparison.md",
            QueryType.SPECIFICATION_QUERY: "product.md",
            QueryType.PRODUCT_DETAIL: "product.md",
            QueryType.PRODUCT_LIST: "portfolio.md",
            QueryType.MANUFACTURER_QUERY: "summary.md",
            QueryType.RESEARCH_QUERY: "research.md",
        }
        template_name = template_map.get(plan.query_type, "summary.md")
        template_path = Path(__file__).resolve().parents[4] / "Prompts" / "templates" / template_name
        try:
            return template_path.read_text(encoding="utf-8")
        except OSError:
            return "# Answer\\n- {bullet_1}\\n- {bullet_2}\\n- {bullet_3}"'''

new_func = '''    def _load_intent_template(self, plan: QueryPlan) -> str:
        template_map = {
            QueryType.PRODUCT_COMPARISON: "PRODUCT_COMPARISON.md",
            QueryType.SPECIFICATION_QUERY: "PRODUCT_DETAIL.md",
            QueryType.PRODUCT_DETAIL: "PRODUCT_DETAIL.md",
            "PROCUREMENT_QUERY": "PROCUREMENT_QUERY.md",
            QueryType.PRODUCT_LIST: "DEFAULT.md",
            QueryType.MANUFACTURER_QUERY: "DEFAULT.md",
            QueryType.RESEARCH_QUERY: "DEFAULT.md",
        }
        template_name = template_map.get(plan.query_type, "DEFAULT.md")
        template_path = Path(__file__).parent.parent / "templates" / template_name
        try:
            return template_path.read_text(encoding="utf-8")
        except OSError:
            return "# Answer\\n- {bullet_1}\\n- {bullet_2}\\n- {bullet_3}"'''

if old_func in content:
    content = content.replace(old_func, new_func)
    with open(filepath, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("SUCCESS: Updated _load_intent_template")
else:
    print("ERROR: Could not find _load_intent_template")
