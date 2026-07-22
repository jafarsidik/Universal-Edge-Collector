#!/bin/bash
# Universal Edge Collector - Build & Deploy Package
# Usage: ./scripts/build-and-deploy.sh [SERVER]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
MOCK_DIR="${HOME}/mock"
SERVER="${1:-}"
REMOTE_DIR="/opt/mock/packages"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log()    { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()   { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()  { echo -e "${RED}[ERROR]${NC} $*" >&2; }

build_package() {
    log "Building collector package..."

    cd "$PROJECT_DIR"

    # Clean old builds
    rm -rf dist/

    # Build
    if command -v uv &>/dev/null; then
        uv build
    else
        python3 -m build
    fi

    # Find the .whl file
    WHL_FILE=$(find dist -name "*.whl" | head -1)

    if [ -z "$WHL_FILE" ]; then
        error "Build failed. No .whl file found."
        exit 1
    fi

    log "Package built: $WHL_FILE"
    echo "$WHL_FILE"
}

deploy_local() {
    WHL_FILE="$1"

    log "Copying package to mock/packages/..."
    mkdir -p "${MOCK_DIR}/packages"
    cp "$WHL_FILE" "${MOCK_DIR}/packages/"

    log "Package deployed locally."
    log "Location: ${MOCK_DIR}/packages/$(basename "$WHL_FILE")"
}

deploy_remote() {
    WHL_FILE="$1"
    SERVER="$2"

    log "Deploying to remote server: ${SERVER}..."

    # Create remote directory
    ssh "$SERVER" "mkdir -p $REMOTE_DIR"

    # Copy package
    scp "$WHL_FILE" "${SERVER}:${REMOTE_DIR}/"

    log "Package deployed to ${SERVER}:${REMOTE_DIR}/"
}

show_help() {
    echo "Universal Edge Collector - Build & Deploy Package"
    echo ""
    echo "Usage:"
    echo "  ./scripts/build-and-deploy.sh              Build and deploy locally"
    echo "  ./scripts/build-and-deploy.sh user@server  Build and deploy to remote server"
    echo ""
    echo "Examples:"
    echo "  ./scripts/build-and-deploy.sh"
    echo "  ./scripts/build-and-deploy.sh root@192.168.1.100"
    echo "  ./scripts/build-and-deploy.sh root@collector.domain.com"
    echo ""
}

case "${1:-}" in
    --help|-h)
        show_help
        exit 0
        ;;
esac

# Main
echo ""
log "=== Universal Edge Collector - Build & Deploy ==="
echo ""

# Build
WHL_FILE=$(build_package)

echo ""

# Deploy
if [ -n "$SERVER" ]; then
    deploy_remote "$WHL_FILE" "$SERVER"
else
    deploy_local "$WHL_FILE"
fi

echo ""
log "Done!"
log ""
log "Verify with:"
if [ -n "$SERVER" ]; then
    log "  ssh $SERVER 'ls -la $REMOTE_DIR'"
else
    log "  ls -la ${MOCK_DIR}/packages/"
fi
log ""
log "Test download:"
log "  curl -s http://localhost:18800/api/v1/packages/collector/versions"
log ""
