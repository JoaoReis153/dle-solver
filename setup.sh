
#!/usr/bin/env bash

set -e

VENV="myenv"
PYTHON="python3"

# Create virtual environment if missing
if [ ! -d "$VENV" ]; then
    echo "Creating virtual environment..."
    "$PYTHON" -m venv "$VENV"
fi

# Activate virtual environment
source "$VENV/bin/activate"

# Verify and install dependencies when necessary
MARKER="$VENV/.requirements_installed"

if [ ! -f "$MARKER" ] || [ requirements.txt -nt "$MARKER" ]; then
    echo "Installing dependencies..."
    python -m pip install -r requirements.txt
    touch "$MARKER"
else
    echo "Dependencies already installed."
fi
