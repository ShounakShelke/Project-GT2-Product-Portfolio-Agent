# llm_manager.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\services\llm_manager.py`

## Imports
- `os`
- `app.logger`
- `groq`
- `google`

## Classes
- `LLMManager`

## Functions
- `__init__`
- `generate_response`

## Source Code
```python
import os
from app.logger import get_logger

logger = get_logger(__name__)

class LLMManager:
    def __init__(self):
        self.gemini_key = os.environ.get("GEMINI_API_KEY")
        self.groq_key = os.environ.get("GROQ_API_KEY")

    def generate_response(self, prompt: str) -> str:
        answer = None
        
        if self.groq_key:
            try:
                import groq
                client = groq.Groq(api_key=self.groq_key)
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "You are a helpful AI assistant. Answer the user's question based ONLY on the provided context."},
                        {"role": "user", "content": prompt}
                    ]
                )
                answer = response.choices[0].message.content
                return answer
            except Exception as e:
                logger.warning("Groq unavailable. Falling back to Gemini.")

        if not answer and self.gemini_key:
            try:
                from google import genai
                client = genai.Client(api_key=self.gemini_key)
                response = client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=prompt
                )
                answer = response.text
                return answer
            except Exception as e:
                logger.error("Gemini LLM Generation failed.")
                
        if not answer:
            return "Error generating response with LLM. (Keys missing or APIs failed).\nRaw Data retrieved successfully."

```
