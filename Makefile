SHELL  := /bin/bash
VENV   := venv
PYTHON := $(VENV)/bin/python
MARKER := $(VENV)/.requirements_installed

.PHONY: setup run load clean

setup: $(MARKER)

$(MARKER): requirements.txt
	@echo "Setting up virtual environment..."
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements.txt
	@touch $@

run: setup
	@$(PYTHON) main.py $(IDS)

load: setup
	@$(PYTHON) refresh.py $(IDS)

clean:
	rm -rf $(VENV) __pycache__
