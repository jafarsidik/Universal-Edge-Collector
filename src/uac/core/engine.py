"""Main collector engine - orchestrates plugin execution and telemetry collection."""

import logging
import signal
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from uac.config.manager import ConfigManager
    from uac.plugin.manager import PluginManager
    from uac.queue.buffer import TelemetryBuffer
    from uac.transport.client import TransportClient

logger = logging.getLogger(__name__)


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

    def start(self) -> None:
        """Start the collector engine."""
        logger.info("Starting collector engine...")
        self._running = True
        self._setup_signal_handlers()
        self.plugin_manager.load_all()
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
                self._execute_cycle()
            except Exception:
                logger.exception("Error in collector cycle")
            time.sleep(1)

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

    def _send_telemetry(self, batch: list[dict[str, object]]) -> None:
        """Send telemetry batch to cloud."""
        try:
            self.transport.post(
                "/api/v1/telemetry",
                {"events": batch},
            )
            logger.debug("Sent %d telemetry events", len(batch))
        except Exception:
            logger.exception("Failed to send telemetry")
            self.buffer.requeue(batch)

    def _setup_signal_handlers(self) -> None:
        """Register signal handlers for graceful shutdown."""
        signal.signal(signal.SIGTERM, self._handle_signal)
        signal.signal(signal.SIGINT, self._handle_signal)

    def _handle_signal(self, signum: int, frame: object) -> None:
        """Handle shutdown signals."""
        logger.info("Received signal %d, shutting down...", signum)
        self._running = False
