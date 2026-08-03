# api.py

**Path:** `apps\backend\Chatbot_v2\app\api.py`

## Imports
- `fastapi`
- `pydantic`
- `backend.Chatbot_v2.app.logger`
- `backend.Chatbot_v2.app.orchestrator`

## Classes
- `QueryRequest`
- `QueryResponse`

## Functions
- `chat_endpoint`

## Source Code
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from backend.Chatbot_v2.app.logger import get_logger
from backend.Chatbot_v2.app.orchestrator import AgentOrchestrator

logger = get_logger(__name__)
app = FastAPI(title="Chatbot Module V2 API", version="2.0.0")
orchestrator = AgentOrchestrator()


class QueryRequest(BaseModel):
    query: str
    model_version: str = "Portfolio_V1"
    max_thinking: bool = False


class QueryResponse(BaseModel):
    response: str
    model_used: str


@app.post("/chat", response_model=QueryResponse)
def chat_endpoint(request: QueryRequest):
    logger.info(
        f"API Gateway received request: {request.query} with model: {request.model_version}, max_thinking: {request.max_thinking}"
    )
    try:
        answer = orchestrator.process_query(
            request.query, request.model_version, request.max_thinking
        )
        return QueryResponse(response=answer, model_used=request.model_version)
    except Exception:
        logger.error("API Gateway error", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")

```
