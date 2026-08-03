# Deployment Guide

The platform is containerized and designed for cloud-native deployment.

## Prerequisites
- Docker & Docker Compose
- API Keys for OpenAI/Gemini (if using proprietary LLM Formatter)

## Local Deployment

1. **Build the Stack**
```bash
docker-compose up --build -d
```

2. **Verify Health**
```bash
curl http://localhost:8000/health
```

## Production Deployment Considerations

### Kubernetes
The provided `Dockerfile` is stateless (aside from SQLite bindings, which should be mounted to a PersistentVolume). Use the `/health` endpoint for liveness and readiness probes.

### Neo4j Aura
Update the `.env` file to point to the managed Neo4j Aura URI instead of the local cluster.

### Databricks
For massive PDF corpus ingestion, trigger the `pdf_agent.py` parsing logic inside a Databricks Spark notebook, pushing the extracted facts directly to the managed Neo4j instance.

### CI/CD
A GitHub Action is defined in `.github/workflows/deploy.yml` to automatically build the Python 3.11 environment and run linting/testing.
