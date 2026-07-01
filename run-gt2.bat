@echo off
setlocal EnableDelayedExpansion

title Project GT2 Launcher

REM =====================================================
REM Paths & ports
REM =====================================================

set "ROOT=%~dp0"
set "BACKEND_DIR=%ROOT%backend"
set "FRONTEND_DIR=%ROOT%frontend"

set "BACKEND_PORT=8000"
set "FRONTEND_PORT=3000"

set "API_URL=http://127.0.0.1:%BACKEND_PORT%"
set "APP_URL=http://127.0.0.1:%FRONTEND_PORT%"

echo.
echo ==================================================
echo              PROJECT GT2 LAUNCHER
echo ==================================================
echo.

REM =====================================================
REM Validate structure
REM =====================================================

if not exist "%BACKEND_DIR%\app\main.py" (
    echo [ERROR] backend\app\main.py not found.
    echo         Run this script from the Project GT2 repository root.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\package.json" (
    echo [ERROR] frontend\package.json not found.
    pause
    exit /b 1
)

REM =====================================================
REM Neo4j environment checks (backend .env)
REM =====================================================

echo Checking Neo4j environment variables...

set "NEO4J_URI="
set "NEO4J_USERNAME="
set "NEO4J_PASSWORD="

if exist "%BACKEND_DIR%\.env" (
    for /f "usebackq tokens=1,* delims==" %%A in (`findstr /B /I "NEO4J_URI NEO4J_USERNAME NEO4J_PASSWORD" "%BACKEND_DIR%\.env"`) do (
        if /I "%%A"=="NEO4J_URI" set "NEO4J_URI=%%B"
        if /I "%%A"=="NEO4J_USERNAME" set "NEO4J_USERNAME=%%B"
        if /I "%%A"=="NEO4J_PASSWORD" set "NEO4J_PASSWORD=%%B"
    )
)

if exist "%ROOT%\.env" (
    for /f "usebackq tokens=1,* delims==" %%A in (`findstr /B /I "NEO4J_URI NEO4J_USERNAME NEO4J_PASSWORD" "%ROOT%\.env"`) do (
        if /I "%%A"=="NEO4J_URI" if not defined NEO4J_URI set "NEO4J_URI=%%B"
        if /I "%%A"=="NEO4J_USERNAME" if not defined NEO4J_USERNAME set "NEO4J_USERNAME=%%B"
        if /I "%%A"=="NEO4J_PASSWORD" if not defined NEO4J_PASSWORD set "NEO4J_PASSWORD=%%B"
    )
)

if not defined NEO4J_URI (
    echo [WARN] NEO4J_URI is not set. Knowledge Graph features may be unavailable.
) else (
    echo   NEO4J_URI=%NEO4J_URI%
)

if not defined NEO4J_USERNAME (
    echo [WARN] NEO4J_USERNAME is not set.
) else (
    echo   NEO4J_USERNAME=%NEO4J_USERNAME%
)

if not defined NEO4J_PASSWORD (
    echo [WARN] NEO4J_PASSWORD is not set.
) else (
    echo   NEO4J_PASSWORD=********
)

echo.

REM =====================================================
REM Find Python
REM =====================================================

where py >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON=py"
) else (
    where python >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Python not found. Install Python 3.11+ and retry.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

REM =====================================================
REM Backend virtual environment
REM =====================================================

if not exist "%BACKEND_DIR%\.venv" (
    echo Creating backend virtual environment...
    cd /d "%BACKEND_DIR%"
    %PYTHON% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

set "VENV_PYTHON=%BACKEND_DIR%\.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo [ERROR] Virtual environment python.exe not found.
    pause
    exit /b 1
)

echo Installing backend requirements...
cd /d "%BACKEND_DIR%"
"%VENV_PYTHON%" -m pip install --upgrade pip >nul
"%VENV_PYTHON%" -m pip install -r "%BACKEND_DIR%\requirements.txt"
if errorlevel 1 (
    echo.
    echo [ERROR] Backend dependency installation failed.
    pause
    exit /b 1
)

REM =====================================================
REM Frontend dependencies
REM =====================================================

echo Installing frontend dependencies...
cd /d "%FRONTEND_DIR%"
call npm install
if errorlevel 1 (
    echo.
    echo [ERROR] Frontend npm install failed.
    pause
    exit /b 1
)

REM =====================================================
REM Start backend
REM =====================================================

echo.
echo Starting FastAPI backend on %API_URL% ...
start "GT2 Backend" cmd /k "cd /d "%BACKEND_DIR%" && "%VENV_PYTHON%" -m uvicorn app.main:app --reload --host 127.0.0.1 --port %BACKEND_PORT%"

echo Waiting for backend health...
set "BACKEND_OK=0"
for /L %%I in (1,1,45) do (
    timeout /t 2 >nul
    powershell -NoProfile -Command "try { $r = Invoke-WebRequest '%API_URL%/health' -UseBasicParsing -TimeoutSec 3; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
    if !errorlevel!==0 (
        set "BACKEND_OK=1"
        goto BACKEND_READY
    )
)

:BACKEND_READY
if "%BACKEND_OK%"=="0" (
    echo [ERROR] Backend did not become healthy within timeout.
    echo         Check the GT2 Backend terminal window for errors.
    pause
    exit /b 1
)
echo Backend is running.

REM =====================================================
REM Neo4j health check via backend
REM =====================================================

echo Checking Neo4j connection...
set "NEO4J_OK=0"
for /L %%I in (1,1,15) do (
    powershell -NoProfile -Command "try { $r = Invoke-RestMethod '%API_URL%/graph/health' -TimeoutSec 5; if ($r.connected -eq $true) { exit 0 } else { exit 1 } } catch { exit 1 }"
    if !errorlevel!==0 (
        set "NEO4J_OK=1"
        goto NEO4J_READY
    )
    timeout /t 2 >nul
)

:NEO4J_READY
if "%NEO4J_OK%"=="0" (
    echo [WARN] Neo4j is not connected. Knowledge Graph page may show disconnected status.
    echo        Verify NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD and that Neo4j is running.
) else (
    echo Neo4j connected.
)

REM =====================================================
REM Start frontend
REM =====================================================

echo.
echo Starting frontend on %APP_URL% ...
start "GT2 Frontend" cmd /k "cd /d "%FRONTEND_DIR%" && set VITE_DRAF_API_URL=%API_URL% && npm run dev -- --host 127.0.0.1 --port %FRONTEND_PORT%"

echo Waiting for frontend...
set "FRONTEND_OK=0"
for /L %%I in (1,1,45) do (
    timeout /t 2 >nul
    powershell -NoProfile -Command "try { $r = Invoke-WebRequest '%APP_URL%' -UseBasicParsing -TimeoutSec 3; if ($r.StatusCode -ge 200 -and $r.StatusCode -lt 500) { exit 0 } else { exit 1 } } catch { exit 1 }"
    if !errorlevel!==0 (
        set "FRONTEND_OK=1"
        goto FRONTEND_READY
    )
)

:FRONTEND_READY
if "%FRONTEND_OK%"=="0" (
    echo [ERROR] Frontend did not start within timeout.
    echo         Check the GT2 Frontend terminal window for errors.
    pause
    exit /b 1
)
echo Frontend is running.

REM =====================================================
REM Open browser
REM =====================================================

echo.
echo Opening %APP_URL% ...
start "" "%APP_URL%"

echo.
echo ==================================================
echo Project GT2 Started Successfully
echo ==================================================
echo.
echo Backend : %API_URL%
echo Frontend: %APP_URL%
echo Neo4j   : %NEO4J_OK% (1=connected, 0=disconnected)
echo.
echo Keep both terminal windows open while using GT2.
echo.

pause
