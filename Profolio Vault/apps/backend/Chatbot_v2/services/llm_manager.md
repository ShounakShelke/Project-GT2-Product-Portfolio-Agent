# llm_manager.py

**Path:** `apps\backend\Chatbot_v2\services\llm_manager.py`

## Imports
- `os`
- `abc`
- `dotenv`
- `app.logger`
- `openai`
- `google`

## Classes
- `LLMProvider`
- `OpenAICompatibleProvider`
- `GeminiProvider`
- `LLMManager`

## Functions
- `generate_response`
- `__init__`
- `generate_response`
- `__init__`
- `generate_response`
- `__init__`
- `_setup_configs`
- `_get_provider`
- `generate_response`

## Source Code
```python
import os
from abc import ABC, abstractmethod
from dotenv import load_dotenv
from app.logger import get_logger

load_dotenv()
logger = get_logger(__name__)


class LLMProvider(ABC):
    @abstractmethod
    def generate_response(self, messages, temperature=0.1, max_tokens=800):
        pass


class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, provider_name, api_key, model, base_url):
        self.provider_name = provider_name
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        from openai import OpenAI

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def generate_response(self, messages, temperature=0.1, max_tokens=800):
        response = self.client.chat.completions.create(
            model=self.model, messages=messages, temperature=temperature, max_tokens=max_tokens
        )
        return response.choices[0].message.content


class GeminiProvider(LLMProvider):
    def __init__(self, provider_name, api_key, model, base_url):
        self.provider_name = provider_name
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        from google import genai

        self.client = genai.Client(api_key=self.api_key)

    def generate_response(self, messages, temperature=0.1, max_tokens=800):
        user_content = messages[-1]["content"]
        system_instruction = ""
        if messages[0]["role"] == "system":
            system_instruction = messages[0]["content"]

        response = self.client.models.generate_content(
            model=self.model,
            contents=user_content,
            config={
                "system_instruction": system_instruction,
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            },
        )
        return response.text


class LLMManager:
    def __init__(self):
        self.provider_configs = []
        self._setup_configs()
        self.instantiated_providers = {}

    def _setup_configs(self):
        for i in range(1, 4):
            prefix = f"LLM{i}_"
            provider_type = os.environ.get(f"{prefix}PROVIDER")
            api_key = os.environ.get(f"{prefix}API_KEY")
            model = os.environ.get(f"{prefix}MODEL")
            base_url = os.environ.get(f"{prefix}BASE_URL")

            if provider_type and api_key:
                self.provider_configs.append(
                    {
                        "id": i,
                        "type": provider_type,
                        "api_key": api_key,
                        "model": model,
                        "base_url": base_url,
                    }
                )

    def _get_provider(self, config):
        provider_id = config["id"]
        if provider_id in self.instantiated_providers:
            return self.instantiated_providers[provider_id]

        p_type = config["type"].lower()
        if p_type == "gemini":
            provider = GeminiProvider(
                config["type"], config["api_key"], config["model"], config["base_url"]
            )
        else:
            provider = OpenAICompatibleProvider(
                config["type"], config["api_key"], config["model"], config["base_url"]
            )

        self.instantiated_providers[provider_id] = provider
        return provider

    def generate_response(
        self,
        prompt: str,
        system_prompt="You are a helpful AI assistant.",
        temperature=0.1,
        max_tokens=800,
    ) -> tuple:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        for config in self.provider_configs:
            try:
                provider = self._get_provider(config)
                response = provider.generate_response(
                    messages, temperature=temperature, max_tokens=max_tokens
                )
                return response, provider.provider_name
            except Exception as e:
                logger.warning(
                    f"Provider {config['type']} (LLM{config['id']}) failed: {e}. Trying next..."
                )
                continue

        return None, "none"

```
