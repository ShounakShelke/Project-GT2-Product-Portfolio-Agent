# api.py

**Path:** `archive\Agent Chatbot\chatbot_module_v2\app\api.py`

## Imports
- `fastapi`
- `pydantic`
- `app.logger`
- `app.orchestrator`

## Classes
- `QueryRequest`
- `QueryResponse`

## Functions
- `chat_endpoint`

## Source Code
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.logger import get_logger
from app.orchestrator import AgentOrchestrator

logger = get_logger(__name__)

app = FastAPI(title="Chatbot Module V2 API", version="2.0.0")
orchestrator = AgentOrchestrator()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str

@app.post("/chat", response_model=QueryResponse)
def chat_endpoint(request: QueryRequest):
    logger.info(f"API Gateway received request: {request.query}")
    try:
        answer = orchestrator.process_query(request.query)
        return QueryResponse(response=answer)
    except Exception as e:
        logger.error("API Gateway error", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

```
