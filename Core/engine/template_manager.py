import os

class ResponseTemplateManager:
    """
    Manages loading and selection of markdown templates.
    """
    def __init__(self, templates_dir: str = "Prompts/templates"):
        self.templates_dir = templates_dir

    def get_template(self, category_name: str) -> str:
        """
        Dynamically loads the template based on the category name or template name.
        """
        # Map logical names to filenames
        mapping = {
            "Comparison": "comparison.md",
            "Portfolio": "portfolio.md",
            "Technical": "technical.md",
            "Executive": "executive.md",
            "Research": "research.md",
            "Summary": "summary.md",
            "Product": "product.md",
            "Recommendation": "recommendation.md",
            "Market": "market.md"
        }
        
        filename = mapping.get(category_name, "summary.md")
        filepath = os.path.join(self.templates_dir, filename)
        
        if not os.path.exists(filepath):
            # Fallback
            return "# {title}\n\n{content}\n"
            
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
