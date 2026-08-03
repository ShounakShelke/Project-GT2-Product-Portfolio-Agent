# main.py

**Path:** `apps\backend\Chatbot_v2\app\main.py`

## Imports
- `os`
- `sys`
- `pathlib`
- `dotenv`
- `app.logger`
- `core.pipelines.rag_pipeline`
- `services.llm_manager`

## Classes

## Functions
- `main`

## Source Code
```python
import os
import sys
from pathlib import Path

# 1. Fix ModuleNotFoundError by adding the project root to sys.path
# This ensures that 'app', 'services', 'pipelines', etc. are discoverable
# regardless of whether the script is run from the root or from the app folder.
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent
sys.path.append(str(project_root))

from dotenv import load_dotenv
from app.logger import get_logger

# 2. Load .env IMMEDIATELY
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

# Now import other modules
from core.pipelines.rag_pipeline import RAGPipeline
from services.llm_manager import LLMManager

logger = get_logger(__name__)


def main():
    # Verify critical environment variables
    tavily_key = os.getenv("TAVILY_API_KEY")
    logger.info(f"Environment Check - TAVILY loaded: {bool(tavily_key)}")

    # Initialize LLM Manager (which now does lazy loading)
    llm_manager = LLMManager()

    # Initialize RAG Pipeline
    pipeline = RAGPipeline()

    print("\n" + "=" * 60)
    print(" 🤖 OEM Product Portfolio Intelligence Agent (v1.5)")
    print("=" * 60)
    print("Type 'exit' or 'quit' to close the chatbot.\n")

    while True:
        try:
            query = input("🧑 You: ").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit"]:
                break

            # Process query through pipeline
            response = pipeline.run(query)

            print("\n" + "─" * 60)
            print("🤖 Agent Response:")
            print("─" * 60)
            print(response)
            print("\n" + "─" * 60 + "\n")

        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Unexpected error in main loop: {e}", exc_info=True)
            print(f"\n❌ An error occurred: {e}")


if __name__ == "__main__":
    main()

```
