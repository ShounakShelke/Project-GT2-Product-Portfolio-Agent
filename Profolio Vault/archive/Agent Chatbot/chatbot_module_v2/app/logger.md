# logger.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\app\logger.py`

## Imports
- `sys`
- `os`
- `logging`

## Classes
- `SingleLineFormatter`

## Functions
- `get_logger`
- `format`

## Source Code
```python
import sys
import os
import logging

class SingleLineFormatter(logging.Formatter):
    def format(self, record):
        record.message = record.getMessage()
        if self.usesTime():
            record.asctime = self.formatTime(record, self.datefmt)
        
        # Suppress stack trace in output completely and replace it with a single line
        if record.exc_info:
            err_msg = str(record.exc_info[1])
            record.exc_info = None
            record.exc_text = None
            msg = f"[{record.levelname}] {record.message} - Exception: {err_msg}"
        else:
            msg = f"[{record.levelname}] {record.message}"
            
        return msg

def get_logger(name):
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        
        # Console handler (Single line)
        console_handler = logging.StreamHandler(sys.stdout)
        console_formatter = SingleLineFormatter()
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
        
        # File handler (Full tracebacks for warnings/errors)
        os.makedirs("logs", exist_ok=True)
        file_handler = logging.FileHandler("logs/error.log", encoding="utf-8")
        file_handler.setLevel(logging.WARNING)
        file_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        # Disable propagation so we don't get duplicate logs from root
        logger.propagate = False
    return logger

# Example usage:
# logger = get_logger(__name__)
# logger.info("Application started")
# try:
#     1 / 0
# except Exception as e:
#     logger.error("Failed to perform division", exc_info=True)

```
