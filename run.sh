#!/bin/bash
echo "========================================"
echo "Starting GT2 Monorepo (Production Ready)"
echo "========================================"

cd "$(dirname "$0")"

echo "Installing Backend..."
cd apps/backend
if [ -f "pyproject.toml" ]; then
    uv sync || pip install -r requirements.txt
fi
cd ../..

echo "Installing Frontend..."
cd apps/frontend
if [ -f "package.json" ]; then
    npm install
fi
cd ../..

echo "Starting Backend..."
(cd apps/backend && uv run python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000) &
BACKEND_PID=$!

echo "Starting Frontend..."
(cd apps/frontend && npm run dev) &
FRONTEND_PID=$!

echo "Waiting for backend health check..."
while ! curl -s http://localhost:8000/health > /dev/null; do
    sleep 2
done
echo "Backend is healthy!"

if command -v xdg-open > /dev/null; then
    xdg-open http://localhost:5173
elif command -v open > /dev/null; then
    open http://localhost:5173
fi

wait $BACKEND_PID $FRONTEND_PID
