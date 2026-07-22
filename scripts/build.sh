#!/bin/bash
# Build the UAC package
set -euo pipefail

echo "Building Universal Edge Collector..."
python -m build
echo "Build complete. Check dist/ directory."
