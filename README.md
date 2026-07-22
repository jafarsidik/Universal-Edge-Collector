# Universal Edge Collector

Enterprise Monitoring & Security Observability Platform - Edge Collector Agent

## Overview

The Universal Edge Collector is a lightweight agent installed on customer infrastructure that collects telemetry from various devices (firewalls, servers, network equipment) and securely transmits normalized data to the cloud SaaS platform.

## Architecture

- **Edge Computing**: All communication is HTTPS outbound only
- **Plugin System**: Modular, vendor-agnostic data collection
- **Cloud-Controlled**: Configuration managed from cloud dashboard
- **Normalized Telemetry**: Standardized data format regardless of source

## Installation

```bash
# One-line install
curl -fsSL https://collector.domain.com/install.sh?token=YOUR_TOKEN | sudo bash

# Or manual install
pip install uac
uac install --token YOUR_TOKEN --cloud-url https://cloud.domain.com
uac start
```

## Development

```bash
# Setup development environment
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check src/ plugins/ sdk/
mypy src/
```

## Project Structure

```
universal-edge-collector/
├── src/uac/           # Core collector package
├── plugins/           # Vendor-specific plugins
├── sdk/               # Plugin development SDK
├── installer/         # Installation scripts
├── tests/             # Test suite
├── docs/              # Documentation
└── scripts/           # Development scripts
```

## License

Proprietary - Commercial License
