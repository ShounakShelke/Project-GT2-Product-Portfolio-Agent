Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Starting GT2 Monorepo (Production Ready)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Backend
Write-Host "Installing Backend..." -ForegroundColor Green
Set-Location apps\backend
if (Test-Path pyproject.toml) {
    uv sync
} else {
    pip install -r requirements.txt
}
Set-Location ..\..

# Frontend
Write-Host "Installing Frontend..." -ForegroundColor Green
Set-Location apps\frontend
if (Test-Path package.json) {
    npm install
}
Set-Location ..\..

# Start Backend
Write-Host "Starting Backend..." -ForegroundColor Green
Start-Process -NoNewWindow -FilePath "cmd.exe" -ArgumentList "/c cd apps\backend && uv run python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

# Start Frontend
Write-Host "Starting Frontend..." -ForegroundColor Green
Start-Process -NoNewWindow -FilePath "cmd.exe" -ArgumentList "/c cd apps\frontend && npm run dev"

# Health check
Write-Host "Waiting for backend health check..." -ForegroundColor Yellow
while ($true) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
        if ($response.StatusCode -eq 200) { break }
    } catch {
        Start-Sleep -Seconds 2
    }
}
Write-Host "Backend is healthy!" -ForegroundColor Green
Start-Process "http://localhost:5173"
