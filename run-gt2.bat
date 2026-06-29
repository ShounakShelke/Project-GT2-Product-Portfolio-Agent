@echo off
setlocal

set "ROOT=%~dp0"
set "BACKEND_DIR=%ROOT%backend"
set "FRONTEND_DIR=%ROOT%frontend"
set "BACKEND_RUNNING=0"
set "BACKEND_PORT="
set "FRONTEND_PORT="

title Project GT2 Launcher

echo.
echo ==========================================
echo  Project GT2 One-Click Project Launcher
echo ==========================================
echo.

if not exist "%BACKEND_DIR%\app\main.py" (
  echo Backend entrypoint not found:
  echo %BACKEND_DIR%\app\main.py
  pause
  exit /b 1
)

if not exist "%FRONTEND_DIR%\package.json" (
  echo Frontend package.json not found:
  echo %FRONTEND_DIR%\package.json
  pause
  exit /b 1
)

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python was not found. Install Python or add it to PATH.
    pause
    exit /b 1
  )
  set "PYTHON_CMD=python"
) else (
  set "PYTHON_CMD=py"
)

where npm >nul 2>nul
if errorlevel 1 (
  echo npm was not found. Install Node.js/npm or add it to PATH.
  pause
  exit /b 1
)

for /f "delims=" %%S in ('powershell -NoProfile -ExecutionPolicy Bypass -Command "try { (Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2).status } catch { '' }"') do set "BACKEND_HEALTH=%%S"

if /i "%BACKEND_HEALTH%"=="ok" (
  set "BACKEND_PORT=8000"
  set "BACKEND_RUNNING=1"
) else (
  for /f "delims=" %%P in ('powershell -NoProfile -ExecutionPolicy Bypass -Command "foreach ($p in 8000..8010) { $listener = $null; try { $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Parse('127.0.0.1'), $p); $listener.Start(); $listener.Stop(); Write-Output $p; break } catch { if ($listener) { $listener.Stop() } } }"') do if not defined BACKEND_PORT set "BACKEND_PORT=%%P"
)

if not defined BACKEND_PORT (
  echo No free backend port found between 8000 and 8010.
  echo Close the existing process using port 8000 or restart the machine.
  pause
  exit /b 1
)

for /f "delims=" %%P in ('powershell -NoProfile -ExecutionPolicy Bypass -Command "foreach ($p in 5173..5183) { $listener = $null; try { $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Parse('127.0.0.1'), $p); $listener.Start(); $listener.Stop(); Write-Output $p; break } catch { if ($listener) { $listener.Stop() } } }"') do if not defined FRONTEND_PORT set "FRONTEND_PORT=%%P"

if not defined FRONTEND_PORT (
  echo No free frontend port found between 5173 and 5183.
  echo Close the existing frontend dev server or restart the machine.
  pause
  exit /b 1
)

set "API_URL=http://127.0.0.1:%BACKEND_PORT%"
set "APP_URL=http://127.0.0.1:%FRONTEND_PORT%"

if "%BACKEND_RUNNING%"=="1" (
  echo Reusing existing healthy backend at %API_URL% ...
) else (
  echo Installing backend dependencies (neo4j, fastapi, etc.) ...
  %PYTHON_CMD% -m pip install -r "%BACKEND_DIR%\requirements.txt" --quiet
  if errorlevel 1 (
    echo WARNING: pip install encountered errors. Continuing anyway...
  ) else (
    echo Dependencies installed successfully.
  )
  echo Starting backend at %API_URL% ...
  start "Project GT2 Backend API" /D "%BACKEND_DIR%" cmd /k "%PYTHON_CMD% -m uvicorn app.main:app --host 127.0.0.1 --port %BACKEND_PORT%"
)

echo Starting frontend at %APP_URL% ...
set "VITE_DRAF_API_URL=%API_URL%"
start "Project GT2 Frontend" /D "%FRONTEND_DIR%" cmd /k "npm run dev -- --host 127.0.0.1 --port %FRONTEND_PORT%"

echo Waiting for servers to start...
timeout /t 5 /nobreak >nul

echo Opening %APP_URL% ...
start "" "%APP_URL%"

echo.
echo Project GT2 is launching.
echo Backend:  %API_URL%
echo Frontend: %APP_URL%
echo.
echo Keep the two terminal windows open while using the app.
echo Close those windows to stop the project.
echo.
pause
