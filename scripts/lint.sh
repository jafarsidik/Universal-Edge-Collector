#!/bin/bash
# Run linting and type checking
set -euo pipefail

echo "Running ruff..."
ruff check src/ plugins/ sdk/ tests/

echo "Running ruff format check..."
ruff format --check src/ plugins/ sdk/ tests/

echo "Running mypy..."
mypy src/

echo "All checks passed."
