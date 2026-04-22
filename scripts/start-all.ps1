$ErrorActionPreference = "Stop"

Write-Host "== AI Studio: starting backend + frontend ==" -ForegroundColor Cyan

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $root

Write-Host "Workspace: $root"

# --- Backend ---
$backend = Join-Path $root "backend"
$venv = Join-Path $backend ".venv"
$python = Join-Path $venv "Scripts\python.exe"

if (!(Test-Path $python)) {
  Write-Host "Creating backend venv..." -ForegroundColor Yellow
  py -3.10 -m venv $venv
}

Write-Host "Installing backend deps..." -ForegroundColor Yellow
& $python -m pip install --upgrade pip
& $python -m pip install -r (Join-Path $backend "requirements.txt")

Write-Host "Starting backend (FastAPI)..." -ForegroundColor Green
Start-Process -WindowStyle Normal -WorkingDirectory $backend -FilePath $python -ArgumentList @(
  "-m","uvicorn","app.main:app",
  "--host","127.0.0.1","--port","8787","--reload"
)

# --- Frontend ---
$frontend = Join-Path $root "frontend"
Write-Host "Installing frontend deps..." -ForegroundColor Yellow
Push-Location $frontend
try {
  npm install
  Write-Host "Starting frontend (Vite)..." -ForegroundColor Green
  Start-Process -WindowStyle Normal -WorkingDirectory $frontend -FilePath "npm" -ArgumentList @("run","dev","--","--host","127.0.0.1","--port","5173")
} finally {
  Pop-Location
}

Write-Host ""
Write-Host "Frontend: http://127.0.0.1:5173" -ForegroundColor Cyan
Write-Host "Backend:  http://127.0.0.1:8787" -ForegroundColor Cyan
Write-Host ""
Write-Host "If ComfyUI is not running, set AISTUDIO_COMFYUI_DIR and retry." -ForegroundColor DarkGray

