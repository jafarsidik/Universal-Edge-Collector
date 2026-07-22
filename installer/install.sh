#!/bin/bash
# Universal Edge Collector - Installer
# Usage: curl -fsSL https://collector.domain.com/install.sh?token=xxx | sudo bash
set -euo pipefail

COLLECTOR_VERSION="${COLLECTOR_VERSION:-latest}"
INSTALL_DIR="${INSTALL_DIR:-/opt/uac}"
CONFIG_DIR="${CONFIG_DIR:-/etc/uac}"
SERVICE_NAME="uac-collector"
TOKEN="${UAC_TOKEN:-}"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log()    { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()   { echo -e "${YELLOW}[WARN]${NC} $*"; }
error()  { echo -e "${RED}[ERROR]${NC} $*" >&2; }

check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This installer must be run as root (use sudo)"
        exit 1
    fi
}

check_python() {
    if ! command -v python3 &>/dev/null; then
        error "Python 3.12+ is required but not found"
        exit 1
    fi
    PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    log "Found Python $PYTHON_VERSION"
}

install_collector() {
    log "Installing Universal Edge Collector..."
    
    mkdir -p "$INSTALL_DIR" "$CONFIG_DIR"
    
    if command -v pip3 &>/dev/null; then
        pip3 install --break-system-packages "uac${COLLECTOR_VERSION:+==$COLLECTOR_VERSION}" 2>/dev/null || \
        pip3 install "uac${COLLECTOR_VERSION:+==$COLLECTOR_VERSION}"
    else
        python3 -m pip install "uac${COLLECTOR_VERSION:+==$COLLECTOR_VERSION}"
    fi
    
    log "Collector installed to $INSTALL_DIR"
}

install_service() {
    log "Installing systemd service..."
    
    cat > "/etc/systemd/system/${SERVICE_NAME}.service" << EOF
[Unit]
Description=Universal Edge Collector
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
ExecStart=$(which uac) start
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME"
    log "Service installed and enabled"
}

enroll() {
    if [[ -n "$TOKEN" ]]; then
        log "Enrolling with token..."
        uac install --token "$TOKEN" --cloud-url "${UAC_CLOUD_URL:-}"
        log "Enrollment complete"
    else
        warn "No token provided. Run 'uac install --token <TOKEN> --cloud-url <URL>' manually."
    fi
}

start_service() {
    log "Starting collector service..."
    systemctl start "$SERVICE_NAME"
    systemctl status "$SERVICE_NAME" --no-pager || true
}

main() {
    log "Universal Edge Collector Installer"
    log "=================================="
    
    check_root
    check_python
    install_collector
    install_service
    enroll
    start_service
    
    log ""
    log "Installation complete!"
    log "Service: $SERVICE_NAME"
    log "Config:  $CONFIG_DIR"
    log "Logs:    journalctl -u $SERVICE_NAME -f"
}

main "$@"
