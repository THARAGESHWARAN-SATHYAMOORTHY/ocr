PYTHON := python3
RUFF   := $(PYTHON) -m ruff

SRC := main.py config.py backend frontend

.PHONY: help install-dev format lint check fix label-imports clean run all

help:
	@echo "OCR developer tasks"
	@echo ""
	@echo "  make install-dev  Install dev tooling (ruff)"
	@echo "  make format       Auto-format code (ruff format)"
	@echo "  make fix          Auto-fix lint issues (unused imports, import order, ...)"
	@echo "  make lint         Report lint issues without modifying files"
	@echo "  make check        CI-style check: format + lint, no changes"
	@echo "  make label-imports Group imports and add # external / # dataflo labels"
	@echo "  make all          Run fix, label-imports, then format (before committing)"
	@echo "  make clean        Remove __pycache__ and .pyc files"
	@echo "  make run          Launch the Gradio app (python3 main.py)"

install-dev:
	$(PYTHON) -m pip install --upgrade ruff

format:
	$(RUFF) format $(SRC)

fix:
	$(RUFF) check --fix $(SRC)

lint:
	$(RUFF) check $(SRC)

check:
	$(RUFF) format --check $(SRC)
	$(RUFF) check $(SRC)

label-imports:
	$(PYTHON) scripts/label_imports.py $(SRC)

all: fix label-imports format

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run:
	$(PYTHON) main.py
