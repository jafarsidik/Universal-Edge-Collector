# Architecture

## System Overview

The Universal Edge Collector follows an edge computing architecture where:

```
Customer Network
       │
       ▼
Universal Edge Collector (Edge)
       │
       ▼  (HTTPS Outbound Only)
Cloud SaaS Platform
       │
       ▼
Dashboard
```

## Key Principles

1. **No Inbound Connections** - Collector initiates all communication via HTTPS outbound
2. **Plugin Architecture** - Modular, vendor-agnostic data collection
3. **Cloud-Controlled** - All configuration managed from cloud platform
4. **Normalized Telemetry** - Cloud receives only normalized data, never raw vendor format

## Components

### Edge Collector

The collector runs on customer infrastructure and:

- Executes plugins to collect telemetry
- Normalizes all data to a standard format
- Buffers and compresses data
- Sends encrypted telemetry to cloud via HTTPS
- Supports auto-update from cloud

### Plugin System

Plugins are loaded dynamically at runtime:

- `plugin/base.py` - Abstract base class
- `plugin/loader.py` - Dynamic discovery and loading
- `plugin/manager.py` - Lifecycle management
- Each plugin implements `collect()` → returns normalized events

### Transport Layer

- HTTP client using `httpx`
- JWT/Token authentication
- Automatic retry and error handling
- Certificate pinning (optional)

### Configuration

- SQLite local database for offline config
- Cloud pushes configuration changes
- Enrolled collector receives plugin list and settings
