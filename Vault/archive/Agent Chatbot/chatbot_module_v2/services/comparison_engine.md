# comparison_engine.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\comparison_engine.py`

## Imports

## Classes
- `ComparisonEngine`

## Functions
- `__init__`
- `compare`

## Source Code
```python
class ComparisonEngine:
    def __init__(self):
        pass

    def compare(self, products: list) -> str:
        if not products or len(products) < 2:
            return "Need at least two products to compare."

        # Collect all unique specification keys across products
        all_specs = set()
        for p in products:
            if "specifications" in p and isinstance(p["specifications"], dict):
                all_specs.update(p["specifications"].keys())
        
        all_specs = sorted(list(all_specs))

        # Build Markdown table
        header = "| Specification | " + " | ".join([p.get("name", "Unknown") for p in products]) + " |"
        separator = "|---|" + "|".join(["---" for _ in products]) + "|"
        
        rows = []
        for spec in all_specs:
            row_data = [f"**{spec.title()}**"]
            for p in products:
                val = p.get("specifications", {}).get(spec, "N/A")
                row_data.append(str(val))
            rows.append("| " + " | ".join(row_data) + " |")

        markdown = f"### Product Comparison\n\n{header}\n{separator}\n" + "\n".join(rows)
        return markdown

```
