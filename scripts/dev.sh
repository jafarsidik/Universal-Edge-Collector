#!/bin/bash
# Development environment setup
set -euo pipefail

echo "Setting up UAC development environment..."

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pip install -r requirements.txt

echo "Development environment ready."
echo "Activate with: source .venv/bin/activate"
