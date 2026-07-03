@echo off
echo Starting Project GT2...
cd %~dp0

echo Starting backend...
start cmd /k "cd backend && uv run uvicorn app.main:app --reload || python -m uvicorn app.main:app --reload"

echo Starting frontend...
start cmd /k "cd frontend && npm run dev"

echo Both frontend and backend have been started in new windows.
pause
