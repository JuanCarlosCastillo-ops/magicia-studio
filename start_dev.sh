#!/usr/bin/env bash
set -euo pipefail

printf '\n=== MagicIA Studio · arranque local ===\n'
[ -f .env ] || cp .env.example .env
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python scripts/init_db.py
python scripts/seed_demo.py
printf '\nAbra http://127.0.0.1:8000\n'
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
