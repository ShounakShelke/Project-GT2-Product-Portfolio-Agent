import json
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class PromptManager:
    """
    Prompt Manager
    Responsibilities:
    - Builds System Prompt
    - Builds Formatting Prompt
    - Builds Retrieval Prompt
    - Builds Reasoning Prompt
    - Builds Model Specific Prompt
    - Builds Domain Prompt
    """

    def __init__(self, config_path: str = "Config/response_modes.json"):
        self.config_path = config_path
        self._load_config()

    def _load_config(self):
        try:
            with open(self.config_path, "r") as f:
                self.config = json.load(f)
        except Exception as e:
            logger.error(f"Failed to load response modes: {e}")
            self.config = {}

    def get_formatting_instructions(self, model_name: str) -> str:
        mode_settings = self.config.get(model_name, {})
        return mode_settings.get("format_instructions", "All answers must be pointwise and concise.")

    def build_system_prompt(self, model_name: str, domain_context: str = "") -> str:
        """
        Constructs the full system prompt dynamically based on the selected model.
        """
        formatting_prompt = self.get_formatting_instructions(model_name)
        domain_prompt = f"Domain Context: {domain_context}" if domain_context else ""
        
        system_prompt = f"""
        You are Profolio, an enterprise-grade AI for Tata Motors Digital AI Labs.
        Your goal is to provide highly accurate, retrieval-first answers.
        
        {domain_prompt}
        
        Formatting Rules:
        {formatting_prompt}
        """
        return system_prompt.strip()

class ModelRouter:
    """
    Model Router
    Responsibilities:
    - Routes to specific configurations based on the model chosen.
    - Manages token budgets and prompts.
    """
    def __init__(self, prompt_manager: PromptManager):
        self.prompt_manager = prompt_manager

    def get_model_config(self, model_name: str) -> Dict[str, Any]:
        """
        Returns the specific config (tokens, formatting level, limits) for the model.
        """
        return self.prompt_manager.config.get(model_name, {})

    def route(self, model_name: str, query: str, context: str) -> str:
        """
        Determines the execution path and prompt based on the selected model.
        """
        system_prompt = self.prompt_manager.build_system_prompt(model_name)
        # Here we would pass `system_prompt` and `context` to the LLM backend.
        logger.info(f"Routing to {model_name} with specific formatting rules.")
        return system_prompt
