# main.py

**Path:** `archive\Agent Chatbot\chatbot_module\main.py`

## Imports
- `os`
- `sys`
- `chatbot`

## Classes

## Functions

## Source Code
```python
"""
OEM Product Portfolio Agent — Entry Point
==========================================
Run this file to start the interactive CLI chatbot.

Usage:
    python main.py
"""

import os
import sys

# Ensure the chatbot_module directory is on the path
_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

from chatbot import run

if __name__ == "__main__":
    run()

```
