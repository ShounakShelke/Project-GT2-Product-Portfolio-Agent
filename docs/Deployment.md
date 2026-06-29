# Deployment Guide

## Prerequisites
- Node.js (v18+)
- Python (3.11+)
- Neo4j Desktop (v5.25+)

## Backend Deployment
1. Start Neo4j Desktop on `localhost:7687` with standard credentials (`neo4j` / `abcde12345`).
2. Navigate to `/backend`.
3. Set environment variables from `.env`
4. Run `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## Frontend Deployment
1. Navigate to `/frontend`.
2. Run `npm install`
3. Run `npm run build`
4. Serve the `dist` folder or use `npm run preview`.
