# Deployment Guide

## Installation Methods

### 1. One-Line Install (Recommended)

```bash
curl -fsSL https://collector.domain.com/install.sh?token=YOUR_TOKEN | sudo bash
```

### 2. Manual Install

```bash
pip install uac
uac install --token YOUR_TOKEN --cloud-url https://cloud.domain.com
uac start
```

### 3. Docker

```bash
docker run -d \
  --name uac-collector \
  -e UAC_TOKEN=YOUR_TOKEN \
  -e UAC_CLOUD_URL=https://cloud.domain.com \
  ghcr.io/yourorg/uac:latest
```

### 4. Systemd Service

```bash
sudo systemctl enable uac-collector
sudo systemctl start uac-collector
```

## Configuration

Configuration is managed by the cloud platform. Local config stored at:

- **Linux**: `/etc/uac/config.yaml`
- **Windows**: `C:\Program Files\uac\config.yaml`
- **Docker**: `/etc/uac/config.yaml`

## Monitoring

```bash
# Check status
uac status

# View logs
journalctl -u uac-collector -f

# Check health
curl http://localhost:8080/health
```

## Updating

```bash
pip install --upgrade uac
sudo systemctl restart uac-collector
```

Or use auto-update from cloud dashboard.
