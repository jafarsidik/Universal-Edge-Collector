"""Main collector engine - orchestrates plugin execution and telemetry collection."""

import logging
import signal
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from uac.config.manager import ConfigManager
    from uac.plugin.manager import PluginManager
    from uac.queue.buffer import TelemetryBuffer
    from uac.transport.client import TransportClient

logger = logging.getLogger(__name__)

CONFIG_REFRESH_INTERVAL = 60


class CollectorEngine:
    """Core engine that runs the collector loop."""

    def __init__(
        self,
        config: "ConfigManager",
        plugin_manager: "PluginManager",
        buffer: "TelemetryBuffer",
        transport: "TransportClient",
    ) -> None:
        self.config = config
        self.plugin_manager = plugin_manager
        self.buffer = buffer
        self.transport = transport
        self._running = False
        self._shutdown_event = False
        self._last_config_refresh: float = 0
        self._active_devices: dict[str, dict[str, Any]] = {}

    def start(self) -> None:
        """Start the collector engine."""
        logger.info("Starting collector engine...")
        self._running = True
        self._setup_signal_handlers()
        self.plugin_manager.load_all()
        self._refresh_config()
        self._run_loop()

    def stop(self) -> None:
        """Stop the collector engine gracefully."""
        logger.info("Stopping collector engine...")
        self._running = False
        self.plugin_manager.unload_all()
        self.transport.close()
        logger.info("Collector engine stopped.")

    def _run_loop(self) -> None:
        """Main execution loop."""
        while self._running:
            try:
                if self._should_refresh_config():
                    self._refresh_config()
                self._execute_cycle()
            except Exception:
                logger.exception("Error in collector cycle")
            time.sleep(1)

    def _should_refresh_config(self) -> bool:
        return (
            time.time() - self._last_config_refresh
            > CONFIG_REFRESH_INTERVAL
        )

    def _refresh_config(self) -> None:
        try:
            cfg = self.config.load()
            if not cfg.collector_id or not cfg.cloud_url:
                return

            self.transport.base_url = cfg.cloud_url.rstrip("/")
            response = self.transport.get("/api/v1/config")
            self._sync_devices_from_config(response)
            self._last_config_refresh = time.time()
            logger.debug("Config refreshed from cloud")
        except Exception as e:
            logger.warning("Failed to refresh config: %s", e)

    def _sync_devices_from_config(
        self, config: dict[str, Any]
    ) -> None:
        devices = config.get("devices", [])
        plugin_configs = config.get("plugins", [])

        current_ids = {d["device_id"] for d in devices}

        for device_id in list(self._active_devices):
            if device_id not in current_ids:
                self._deactivate_device(device_id)

        for device in devices:
            device_id = device.get("device_id", "")
            vendor = device.get("vendor", "")
            existing = self._active_devices.get(device_id)

            if existing:
                if existing.get("polling_interval") != device.get(
                    "polling_interval"
                ):
                    self._deactivate_device(device_id)
                else:
                    continue

            plugin_name = self._vendor_to_plugin(vendor)
            if not plugin_name:
                continue

            plugin_enabled = any(
                p["name"] == plugin_name and p.get("enabled")
                for p in plugin_configs
            )
            if not plugin_enabled:
                continue

            self._activate_device(device, plugin_name)

    def _activate_device(
        self, device: dict[str, Any], plugin_name: str
    ) -> None:
        device_id = device.get("device_id", "")
        try:
            self.plugin_manager.activate(
                plugin_name, device
            )
            self._active_devices[device_id] = device
            logger.info(
                "Activated device %s (%s)",
                device_id,
                device.get("name", ""),
            )
        except Exception as e:
            logger.error(
                "Failed to activate device %s: %s",
                device_id,
                e,
            )

    def _deactivate_device(self, device_id: str) -> None:
        self._active_devices.pop(device_id, None)
        logger.info("Deactivated device %s", device_id)

    def _vendor_to_plugin(self, vendor: str) -> str:
        mapping = {
            "mikrotik": "mikrotik",
            "fortinet": "fortigate",
            "fortigate": "fortigate",
            "paloaltonetworks": "paloalto",
            "paloalto": "paloalto",
        }
        return mapping.get(vendor.lower(), "")

    def _execute_cycle(self) -> None:
        """Execute a single collection cycle."""
        for plugin in self.plugin_manager.get_active_plugins():
            try:
                telemetry = plugin.collect()
                if telemetry:
                    self.buffer.enqueue(telemetry)
            except Exception:
                logger.exception(
                    "Plugin %s collection failed", plugin.name
                )

        batch = self.buffer.flush()
        if batch:
            self._send_telemetry(batch)

    def _send_telemetry(
        self, batch: list[dict[str, object]]
    ) -> None:
        """Send telemetry batch to cloud."""
        try:
            self.transport.post(
                "/api/v1/telemetry",
                {"events": batch},
            )
            logger.debug(
                "Sent %d telemetry events", len(batch)
            )
        except Exception:
            logger.exception("Failed to send telemetry")
            self.buffer.requeue(batch)

    def _setup_signal_handlers(self) -> None:
        """Register signal handlers for graceful shutdown."""
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)

    def _handle_signal(self, signum: int, frame: object) -> None:
        """Handle shutdown signals."""
        logger.info(
            "Received signal %d, shutting down...", signum
        )
        self._running = False
