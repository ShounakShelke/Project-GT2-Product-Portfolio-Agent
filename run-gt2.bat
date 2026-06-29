```bat
@echo off
setlocal EnableDelayedExpansion

title Project GT2 Launcher

REM =====================================================
REM Paths
REM =====================================================

set "ROOT=%~dp0"
set "BACKEND_DIR=%ROOT%backend"
set "FRONTEND_DIR=%ROOT%frontend"

set "BACKEND_PORT=8000"
set "FRONTEND_PORT=5173"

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
    echo ERROR: backend\app\main.py not found.
    pause
    exit /b 1
)

if not exist "%FRONTEND_DIR%\package.json" (
    echo ERROR: frontend\package.json not found.
    pause
    exit /b 1
)

REM =====================================================
REM Kill old processes
REM =====================================================

echo Cleaning previous processes...
taskkill /F /IM node.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
taskkill /F /IM py.exe >nul 2>&1

timeout /t 2 >nul

REM =====================================================
REM Find Python
REM =====================================================

where py >nul 2>&1
if %errorlevel%==0 (
    set "PYTHON=py"
) else (
    where python >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERROR: Python not found.
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

REM =====================================================
REM Backend Virtual Environment
REM =====================================================

if not exist "%BACKEND_DIR%\.venv" (
    echo Creating backend virtual environment...
    cd /d "%BACKEND_DIR%"
    %PYTHON% -m venv .venv
)

set "VENV_PYTHON=%BACKEND_DIR%\.venv\Scripts\python.exe"

if not exist "%VENV_PYTHON%" (
    echo ERROR: Virtual environment creation failed.
    pause
    exit /b 1
)

echo Installing backend requirements...

"%VENV_PYTHON%" -m pip install --upgrade pip
"%VENV_PYTHON%" -m pip install -r "%BACKEND_DIR%\requirements.txt"

if errorlevel 1 (
    echo.
    echo ERROR installing backend dependencies.
    pause
    exit /b 1
)

REM =====================================================
REM Install frontend dependencies
REM =====================================================

if not exist "%FRONTEND_DIR%\node_modules" (
    echo Installing frontend dependencies...
    cd /d "%FRONTEND_DIR%"
    call npm install
)

REM =====================================================
REM Start Backend
REM =====================================================

echo.
echo Starting Backend...
echo.

start "GT2 Backend" cmd /k ^
"cd /d "%BACKEND_DIR%" && ^
"%VENV_PYTHON%" -m uvicorn app.main:app --reload --host 127.0.0.1 --port %BACKEND_PORT%"

echo Waiting for backend...

:BACKEND_WAIT

timeout /t 2 >nul

powershell -NoProfile -Command ^
"try { (Invoke-WebRequest '%API_URL%/health' -UseBasicParsing -TimeoutSec 2).StatusCode } catch { '' }" > "%TEMP%\gt2_backend.txt"

set /p STATUS=<"%TEMP%\gt2_backend.txt"

if not "%STATUS%"=="200" (
    goto BACKEND_WAIT
)

echo Backend is running.

REM =====================================================
REM Start Frontend
REM =====================================================

echo.
echo Starting Frontend...
echo.

start "GT2 Frontend" cmd /k ^
"cd /d "%FRONTEND_DIR%" && ^
set VITE_DRAF_API_URL=%API_URL% && ^
npm run dev -- --host 127.0.0.1 --port %FRONTEND_PORT%"

timeout /t 8 >nul

REM =====================================================
REM Open Browser
REM =====================================================

echo Opening browser...

start "" "%APP_URL%"

echo.
echo ==================================================
echo Project GT2 Started Successfully
echo ==================================================
echo.
echo Backend : %API_URL%
echo Frontend: %APP_URL%
echo.
echo Keep both terminal windows open.
echo.

pause
```
