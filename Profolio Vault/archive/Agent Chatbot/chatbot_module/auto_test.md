# auto_test.py

**Path:** `archive\Agent Chatbot\chatbot_module\auto_test.py`

## Imports
- `sys`
- `os`
- `chatbot`
- `time`

## Classes

## Functions

## Source Code
```python
import sys, os

# Force UTF-8 output to avoid ₹ / Unicode encoding errors on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from chatbot import CVChatbot
import time

print('=== AUTO-TEST MODE ===')
bot = CVChatbot()

questions = [
    "Show me all electric trucks offered by Ashok Leyland",
    "Compare Olectra vs JBM Auto for electric buses — specs and key differences",
    "What is the payload capacity and GVW of Tata Motors HCV trucks?",
]

for i, q in enumerate(questions, 1):
    sep = "=" * 70
    print(f'\n{sep}')
    print(f'TEST {i}: {q}')
    print(sep)
    t0 = time.time()
    ans = bot.answer(q)
    elapsed = time.time() - t0
    # Safe print: replace unencodable chars
    safe_ans = ans.encode("utf-8", errors="replace").decode("utf-8")
    print(f'ANSWER:\n{safe_ans}')
    print(f'\n[Response time: {elapsed:.1f}s]')

print('\n=== ALL TESTS COMPLETE ===')

```
