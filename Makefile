SHELL  := /bin/bash
VENV   := venv
PYTHON := $(VENV)/bin/python
MARKER := $(VENV)/.requirements_installed

.DEFAULT_GOAL := help

.PHONY: help setup solve scrape clean

help:
	@echo "Usage:"
	@echo "  make solve [IDS=\"1 2 4\"]   Solve games (prompts if IDS is omitted)"
	@echo "  make scrape [IDS=\"1 2 4\"]  Scrape game data (prompts if IDS is omitted)"
	@echo "  make setup                Create the venv and install dependencies"
	@echo "  make clean                Remove the venv and __pycache__"
	@echo
	@echo "URL IDs:"
	@python3 -c 'from sites import URLS_BY_ID; [print(f"  {i} - {url}") for i, url in URLS_BY_ID.items()]'

setup: $(MARKER)

$(MARKER): requirements.txt
	@echo "Setting up virtual environment..."
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	@touch $@

solve: setup
	@$(PYTHON) main.py $(IDS)

scrape: setup
	@$(PYTHON) refresh.py $(IDS)

clean:
	rm -rf $(VENV) __pycache__
