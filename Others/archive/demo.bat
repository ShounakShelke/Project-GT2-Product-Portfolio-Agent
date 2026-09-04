@echo off
:: Project GT2 Demo Script and Run Guide
echo =======================================
echo Project GT2 - Run Guide and Demo
echo =======================================
echo.

echo [1/4] Installing dependencies...
call npm install
cd frontend && call npm install && cd ..
cd backend && call uv sync --frozen && cd ..
echo Dependencies installed successfully!
echo.

echo [2/4] Starting Backend (Port 8000)...
start cmd /k "cd backend && uv run uvicorn app.main:app --reload --port 8000"
echo Backend started in a new window.
echo.

echo [3/4] Starting Frontend (Port 5173)...
start cmd /k "cd frontend && npm run dev"
echo Frontend started in a new window.
echo.

echo Waiting for backend to initialize (10 seconds)...
timeout /t 10 /nobreak >nul
echo.

echo [4/4] Testing Backend Queries...
echo ---------------------------------------
echo Testing /health endpoint:
curl -s http://localhost:8000/health
echo.
echo.

echo Testing /query endpoint (v1 standard query):
curl -s -X POST http://localhost:8000/query -H "Content-Type: application/json" -d "{\"query\": \"Compare Tata Signa and BharatBenz 2823C\"}"
echo.
echo.

echo Testing /query endpoint (v2 maxthinking query):
curl -s -X POST http://localhost:8000/query -H "Content-Type: application/json" -d "{\"query\": \"Deep analysis of heavy commercial vehicles payload capacity\"}"
echo.
echo.

echo ---------------------------------------
echo Demo script finished successfully!
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo Close this window to keep servers running.
pause
