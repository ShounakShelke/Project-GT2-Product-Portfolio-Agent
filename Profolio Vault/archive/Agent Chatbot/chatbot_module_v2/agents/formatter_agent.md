# formatter_agent.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\agents\formatter_agent.py`

## Imports
- `os`
- `json`
- `app.logger`
- `services.llm_manager`

## Classes
- `FormatterAgent`

## Functions
- `__init__`
- `format_report`

## Source Code
```python
import os
import json
from app.logger import get_logger
from services.llm_manager import LLMManager

logger = get_logger(__name__)

class FormatterAgent:
    def __init__(self):
        self.llm_manager = LLMManager()

    def format_report(self, processed_data):
        logger.info("Formatting final report using LLM")
        
        # Determine sources from processed_data
        sources = set()
        if "kg" in processed_data:
            if processed_data["kg"].get("json"):
                sources.add("Local JSON Knowledge Graph")
            if processed_data["kg"].get("neo4j"):
                sources.add("Neo4j Database")
        
        if "retrieval" in processed_data:
            if processed_data["retrieval"].get("sqlite"):
                sources.add("SQLite Database")
            if processed_data["retrieval"].get("vector"):
                sources.add("Vector Database")
                
        if "research" in processed_data:
            if processed_data["research"].get("web"):
                sources.add("Web Search & Scraping (Crawler/Scraper)")
                
        if not sources:
            sources.add("Fallback Mechanism / Cache")
            
        context_str = json.dumps(processed_data, indent=2)
        
        prompt = f"Context data:\n{context_str}\n\nPlease generate a clean, readable response based ONLY on this data."
        
        answer = self.llm_manager.generate_response(prompt)

        # Append sources to the LLM response
        final_response = f"{answer}\n\n### Sources Referenced:\n"
        for s in sources:
            final_response += f"- {s}\n"
            
        return final_response

```
