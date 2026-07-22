#!/bin/bash
# Universal Edge Collector - Uninstaller
set -euo pipefail

SERVICE_NAME="uac-collector"
INSTALL_DIR="/opt/uac"
CONFIG_DIR="/etc/uac"
DATABASE="collector.db"

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

log()  { echo -e "${GREEN}[INFO]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*" >&2; }

check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This installer must be run as root (use sudo)"
        exit 1
    fi
}

main() {
    log "Uninstalling Universal Edge Collector..."

    check_root

    # Stop and disable service
    log "Stopping service..."
    systemctl stop "$SERVICE_NAME" 2>/dev/null || true
    systemctl disable "$SERVICE_NAME" 2>/dev/null || true

    # Remove service file
    rm -f "/etc/systemd/system/${SERVICE_NAME}.service"
    systemctl daemon-reload

    # Remove config and install dirs
    rm -rf "$CONFIG_DIR"
    rm -rf "$INSTALL_DIR"

    # Remove SQLite database
    rm -f "$DATABASE"

    # Uninstall Python package
    pip3 uninstall -y uac 2>/dev/null || true

    log "Uninstall complete."
}

main "$@"
