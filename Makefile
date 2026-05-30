.PHONY: install run seed test self-check clean zip

install:
	python -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"

run:
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

init:
	python scripts/init_db.py

seed:
	python scripts/seed_demo.py

test:
	pytest -q

self-check:
	python scripts/self_check.py

clean:
	rm -rf .pytest_cache .ruff_cache **/__pycache__ data exports SELF_CHECK_RESULT.json

zip:
	cd .. && zip -r edupilot_os_v1_4.zip edupilot_os_v1_4 -x "edupilot_os_v1_4/.venv/*" "edupilot_os_v1_4/data/*" "edupilot_os_v1_4/exports/*" "edupilot_os_v1_4/**/__pycache__/*"
