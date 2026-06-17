.PHONY: setup train test run down logs
PYTHON ?= python3.11
VENV_PYTHON := .venv/bin/python

setup:
	$(PYTHON) -m venv .venv
	$(VENV_PYTHON) -m pip install --upgrade pip
	$(VENV_PYTHON) -m pip install -r requirements-dev.txt
	PYTHONPATH=. $(VENV_PYTHON) ml/generate_sample_data.py

train:
	PYTHONPATH=. $(VENV_PYTHON) ml/train_model.py

test:
	$(VENV_PYTHON) -m pytest -q

run:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f
