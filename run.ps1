# PQC Browser Demo - Launcher Script
# This starts the server and dashboard together.

$VENV_PYTHON = "$PSScriptRoot\venv\Scripts\python.exe"

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  🛡️  PQC Browser Demo - Launcher" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# 1. Start the Server in a new window
Write-Host "[1/2] Starting PQC Server (server_v6.py)..." -ForegroundColor Yellow
Start-Process -FilePath $VENV_PYTHON -ArgumentList "server_v6.py" -WorkingDirectory $PSScriptRoot -WindowStyle Normal

Start-Sleep -Seconds 2

# 2. Start the Streamlit Dashboard
Write-Host "[2/2] Starting Streamlit Dashboard (dashboard_v9.py)..." -ForegroundColor Yellow
Write-Host ""
Write-Host "  Dashboard will open at: http://localhost:8501" -ForegroundColor Green
Write-Host "  Close the Server window to stop the backend." -ForegroundColor Gray
Write-Host ""

& $VENV_PYTHON -m streamlit run "$PSScriptRoot\dashboard_v9.py"
