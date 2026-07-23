# main.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\app\main.py`

## Imports
- `sys`
- `os`
- `pathlib`
- `uvicorn`
- `app.logger`
- `app.api`
- `app.orchestrator`

## Classes

## Functions
- `run_cli`

## Source Code
```python
import sys
import os
from pathlib import Path

# Ensure the parent directory is in sys.path so we can import 'app', 'agents', etc.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env manually to ensure keys are available for LLMs
_ENV_PATH = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) / ".env"
if _ENV_PATH.exists():
    for _line in _ENV_PATH.read_text(encoding="utf-8").splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _, _v = _line.partition("=")
            os.environ.setdefault(_k.strip(), _v.strip())

# ── Force UTF-8 output (fixes ₹ and other Unicode on Windows) ────
if sys.stdout.encoding and sys.stdout.encoding.lower() not in ("utf-8", "utf8"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import uvicorn
from app.logger import get_logger
from app.api import app
from app.orchestrator import AgentOrchestrator

logger = get_logger(__name__)

def run_cli():
    print("\n" + "="*60)
    print(" 🤖 OEM Product Portfolio Intelligence Agent (V2) ")
    print("="*60)
    print("Type 'exit' or 'quit' to close the chatbot.\n")
    
    orchestrator = AgentOrchestrator()
    
    while True:
        try:
            query = input("🧑 You: ").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit"]:
                print("👋 Goodbye!")
                break
                
            print("\n⏳ Processing (gathering from KG, SQLite, Neo4j, Web)...")
            response = orchestrator.process_query(query)
            
            print("\n" + "─"*60)
            print("🤖 Agent Response:")
            print("─"*60)
            print(response)
            print("─"*60 + "\n")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except EOFError:
            break
        except Exception as e:
            logger.error("CLI error", exc_info=True)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--api":
        logger.info("Starting Chatbot Module V2 API Server...")
        uvicorn.run(app, host="0.0.0.0", port=8000)
    else:
        run_cli()

```
