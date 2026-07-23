# response_generator.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\response_generator.py`

## Imports
- `typing`

## Classes
- `ResponseGenerator`

## Functions
- `generate_prompt`
- `format_final_response`

## Source Code
```python
from typing import Dict, Any, List

class ResponseGenerator:
    """
    Formats the response with Summary, Detailed Analysis, Tables, Sources, Confidence, Recommendations, and Follow-up suggestions.
    This acts as a formatter before/after the LLM call.
    """
    
    def generate_prompt(self, query: str, entities: Dict[str, Any], intent: str, 
                        reasoning: Dict[str, Any], contexts: List[Dict[str, Any]], 
                        template: str) -> str:
        """
        Creates the heavily structured prompt for the LLM.
        """
        prompt = f"You are a professional research analyst.\n\n"
        prompt += f"Question: {query}\n"
        prompt += f"Intent: {intent}\n"
        prompt += f"Entities: {entities}\n\n"
        
        prompt += f"Reasoning Steps:\n"
        for step in reasoning.get('steps', []):
            prompt += f"- {step}\n"
            
        prompt += f"\nTemplate to Use: {template}\n\n"
        
        prompt += f"Facts and Contexts (Ranked & Validated):\n"
        for ctx in contexts:
            prompt += f"- {ctx.get('content', '')}\n"
            
        prompt += "\nFormat your response to include:\n"
        prompt += "1. Summary\n2. Detailed Analysis\n3. Tables (if applicable)\n"
        prompt += "4. Sources (MUST INCLUDE)\n5. Confidence\n6. Recommendations\n7. Follow-up suggestions\n"
        
        return prompt
        
    def format_final_response(self, llm_response: str, contexts: List[Dict[str, Any]]) -> str:
        """
        Ensures the final response has all required sections.
        """
        # In a real scenario, this would parse the LLM output and inject 
        # actual confidence scores and sources if the LLM missed them.
        return llm_response

```
