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
        Simulates the LLM output based on the mode and template, enforcing new formatting constraints.
        """
        format_instr = mode_settings.get("format_instructions", "")
        # In a real LLM call, `format_instr` would be appended to the system prompt.
        
        if mode == "Portfolio-Flash":
            return "- Fact 1\n- Fact 2\n- Fact 3"
        elif mode == "Portfolio-Flash(Max)":
            return "- Fact 1\n- Fact 2\n- Fact 3\n- Fact 4\n- Fact 5\n\n| Feature | Val |\n|---|---|\n| A | B |"
        elif mode == "Portfolio":
            return "- Insight 1\n- Insight 2\n\n| Option | Verdict |\n|---|---|\n| A | Good |\n\n| Specs | Details |\n|---|---|\n| X | Y |"
        elif mode == "Portfolio(Max)":
            return "- Deep Insight 1\n- Deep Insight 2\n- Deep Insight 3\n\n## Detailed Technical Comparison\n| Param | Val |\n|---|---|\n| X | Y |\n\n## Recommendation Matrix\n| Case | Rec |\n|---|---|\n| C1 | R1 |"
        
        return "- Fact 1"

