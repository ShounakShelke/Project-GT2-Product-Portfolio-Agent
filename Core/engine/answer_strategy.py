import json
from .intent_detector import IntentDetector
from .query_classifier import QueryClassifier, QueryCategory
from .template_manager import ResponseTemplateManager
from .markdown_formatter import MarkdownFormatter
from .quality_validator import QualityValidator

class AnswerStrategy:
    """
    Orchestrates the entire response pipeline.
    """
    def __init__(self):
        self.intent_detector = IntentDetector()
        self.classifier = QueryClassifier()
        self.template_manager = ResponseTemplateManager()
        self.formatter = MarkdownFormatter()
        self.validator = QualityValidator()
        self._load_config()
        
    def _load_config(self):
        try:
            with open("Config/response_modes.json", "r") as f:
                self.config = json.load(f)
        except Exception:
            self.config = {}

    def generate_response(self, query: str, context: str, mode: str) -> str:
        """
        Executes the full pipeline: 
        Intent -> Classify -> Template -> LLM (Mock) -> Format -> Validate
        """
        # Step 1 & 2: Intent & Classification
        intent = self.intent_detector.detect(query)
        category, confidence = self.classifier.classify(query, intent)
        
        # Step 3: Template Selection
        template_name = category.name.capitalize()
        template = self.template_manager.get_template(template_name)
        
        # Step 4: Mode Configuration constraints
        mode_settings = self.config.get(mode, {})
        
        # Step 5: LLM Generation (Mocked for architecture implementation)
        raw_response = self._mock_llm_generate(query, context, template, mode, category, mode_settings)
        
        # Step 6: Format
        formatted_response = self.formatter.format(raw_response)
        
        # Step 7: Validate
        is_valid, errors = self.validator.validate(formatted_response, mode)
        if not is_valid:
            # Fallback or retry logic goes here
            formatted_response += "\n\n> [!WARNING]\n> Validation Errors: " + ", ".join(errors)
            
        return formatted_response

    def _mock_llm_generate(self, query, context, template, mode, category, mode_settings) -> str:
        """
        Simulates the LLM output based on the mode and template.
        """
        if mode == "Portfolio_V1":
            return "# Fast Response\n- Fact 1\n- Fact 2\n- Fact 3"
        elif mode == "Portfolio_V1_MAX":
            return "# Structured Response\n| Feature | Val |\n|---|---|\n| A | B |\n\n- Fact 1"
        elif mode == "Portfolio_V2":
            if category.name == "COMPARISON" and "missing" in context.lower():
                return "> **Missing Data:** A complete comparison is not possible because data for one of the requested vehicles is unavailable.\n\n# Executive Summary\nPartial overview based on available data."
            return "# Executive Summary\nProfessional overview.\n\n## Comparison\n| Option | Verdict |\n|---|---|\n| A | Good |\n\n## Recommendation\nChoose A."
        else: # V2_MAX
            if category.name == "COMPARISON" and "missing" in context.lower():
                return "> **Missing Data:** A complete comparison is not possible because data for one of the requested vehicles is unavailable.\n\n# Executive Summary\nPartial overview based on available data."
            return "# Executive Summary\nDeep analysis.\n\n## Detailed Technical Comparison\n| Param | Val |\n|---|---|\n| X | Y |\n\n## SWOT Analysis\n### Strengths\n- S1\n\n## Recommendation Matrix\n| Case | Rec |\n|---|---|\n| C1 | R1 |"
