# API Reference

The platform exposes a FastAPI gateway for frontend or inter-service integration.

## Base URL
`http://localhost:8000`

---

## 1. Chat Endpoint

**POST** `/chat`

Executes the entire Deep Research Orchestrator pipeline.

### Request Body
```json
{
  "query": "Compare the payload capacity of Tata Ace Gold and Ashok Leyland Dost."
}
```

### Response (200 OK)
```json
{
  "response": "The Tata Ace Gold has a payload of... \n\n### Sources Referenced:\n- tatamotors.com\n- ashokleyland.com"
}
```

---

## 2. Health Check

**GET** `/health`

Used for orchestration health probes.

### Response (200 OK)
```json
{
  "status": "healthy",
  "services": {
    "redis": "ok",
    "neo4j": "ok",
    "vector": "ok",
    "sqlite": "ok"
  }
}
```
