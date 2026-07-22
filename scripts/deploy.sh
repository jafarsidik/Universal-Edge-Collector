#!/bin/bash
# Universal Edge Collector - Cloud Server Deployment Script
# Usage: ./scripts/deploy.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
MOCK_DIR="${HOME}/mock"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log()    { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()   { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()  { echo -e "${RED}[ERROR]${NC} $*" >&2; }

check_docker() {
    if ! command -v docker &>/dev/null; then
        error "Docker is not installed."
        echo "Install Docker with:"
        echo "  curl -fsSL https://get.docker.com | sh"
        echo "  sudo usermod -aG docker \$USER"
        echo "  # Then logout and login again"
        exit 1
    fi

    if ! docker info &>/dev/null 2>&1; then
        error "Docker daemon is not running or you don't have permission."
        echo "Try: sudo systemctl start docker"
        echo "Or:  sudo usermod -aG docker \$USER (then re-login)"
        exit 1
    fi

    log "Docker is ready."
}

check_compose() {
    if docker compose version &>/dev/null 2>&1; then
        COMPOSE_CMD="docker compose"
    elif command -v docker-compose &>/dev/null; then
        COMPOSE_CMD="docker-compose"
    else
        error "Docker Compose is not installed."
        exit 1
    fi
    log "Using: $COMPOSE_CMD"
}

check_packages() {
    if [ ! -d "${MOCK_DIR}/packages" ]; then
        mkdir -p "${MOCK_DIR}/packages"
    fi

    WHL_COUNT=$(find "${MOCK_DIR}/packages" -name "*.whl" 2>/dev/null | wc -l)
    if [ "$WHL_COUNT" -eq 0 ]; then
        warn "No .whl packages found in mock/packages/"
        warn "Build and copy your collector package first:"
        echo "  cd ${PROJECT_DIR}"
        echo "  uv build"
        echo "  cp dist/*.whl ${MOCK_DIR}/packages/"
    else
        log "Found $WHL_COUNT package(s) in mock/packages/"
    fi
}

setup_ssl() {
    DOMAIN="${1:-}"
    if [ -z "$DOMAIN" ]; then
        warn "No domain specified. Skipping SSL setup."
        return
    fi

    log "Setting up SSL for ${DOMAIN}..."

    if ! command -v certbot &>/dev/null; then
        warn "Certbot not found. Install with:"
        echo "  sudo apt install certbot python3-certbot-nginx"
        return
    fi

    sudo certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos --email "admin@${DOMAIN}"
    log "SSL certificate installed."
}

deploy() {
    log "Deploying Universal Edge Collector Cloud Server..."
    echo ""

    check_docker
    check_compose
    check_packages

    echo ""
    log "Building and starting services..."
    cd "$MOCK_DIR"
    $COMPOSE_CMD up -d --build

    echo ""
    log "Waiting for API to be healthy..."
    sleep 5

    # Health check
    for i in {1..30}; do
        if curl -sf http://localhost:18800/api/v1/health > /dev/null 2>&1; then
            log "API is healthy!"
            break
        fi
        if [ "$i" -eq 30 ]; then
            error "API failed to start. Check logs with:"
            echo "  $COMPOSE_CMD logs api"
            exit 1
        fi
        sleep 1
    done

    echo ""
    log "=========================================="
    log "Deployment Complete!"
    log "=========================================="
    log ""
    log "API Server: http://localhost:18800"
    log "Nginx:      http://localhost:18080"
    log "API Docs:   http://localhost:18800/docs"
    log ""
    log "Next steps:"
    log "1. Setup SSL: ./scripts/deploy.sh --ssl collector.domain.com"
    log "2. Upload collector package: ./scripts/build-and-deploy.sh"
    log ""
}

show_help() {
    echo "Universal Edge Collector - Deployment Script"
    echo ""
    echo "Usage:"
    echo "  ./scripts/deploy.sh              Deploy cloud server"
    echo "  ./scripts/deploy.sh --ssl DOMAIN Setup SSL certificate"
    echo "  ./scripts/deploy.sh --stop       Stop all services"
    echo "  ./scripts/deploy.sh --logs       Show service logs"
    echo ""
}

case "${1:-}" in
    --help|-h)
        show_help
        ;;
    --ssl)
        deploy
        setup_ssl "${2:-}"
        ;;
    --stop)
        cd "$MOCK_DIR"
        check_compose
        $COMPOSE_CMD down
        log "Services stopped."
        ;;
    --logs)
        cd "$MOCK_DIR"
        check_compose
        $COMPOSE_CMD logs -f
        ;;
    *)
        deploy
        ;;
esac
