# MagicIA Studio v1.7.1 - arranque local Windows PowerShell
$ErrorActionPreference = "Stop"

Write-Host "\n=== MagicIA Studio · arranque local ===" -ForegroundColor Cyan

if (!(Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Creado .env desde .env.example" -ForegroundColor Green
}

if (!(Test-Path ".venv")) {
  python -m venv .venv
  Write-Host "Entorno virtual creado" -ForegroundColor Green
}

. .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts\init_db.py
python scripts\seed_demo.py

Write-Host "\nAbra http://127.0.0.1:8000" -ForegroundColor Yellow
Write-Host "Profesor demo: profesor@edupilot.local / Profe12345!" -ForegroundColor Yellow
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
