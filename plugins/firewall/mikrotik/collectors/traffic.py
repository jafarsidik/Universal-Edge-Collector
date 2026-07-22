"""Traffic collector - real-time bandwidth per interface."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class TrafficCollector(BaseCollector):
    """Collects real-time traffic rates from MikroTik interfaces."""

    @property
    def collector_name(self) -> str:
        return "traffic"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        try:
            results = client.command(
                "/interface monitor once"
            )
        except Exception as e:
            logger.error("Failed to collect traffic: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for entry in results:
            name = entry.get("name", "")
            if not name:
                continue

            rx_rate = entry.get("rx-rate", "0bps")
            tx_rate = entry.get("tx-rate", "0bps")
            rx_byte = entry.get("rx-byte", "0")
            tx_byte = entry.get("tx-byte", "0")

            event = self._make_event(
                event_type="traffic_rate",
                data={
                    "interface": name,
                    "rx_rate": rx_rate,
                    "tx_rate": tx_rate,
                    "rx_rate_bps": self._parse_rate(rx_rate),
                    "tx_rate_bps": self._parse_rate(tx_rate),
                    "rx_bytes": self._safe_int(rx_byte),
                    "tx_bytes": self._safe_int(tx_byte),
                    "fp_rx_rate": entry.get("fp-rx-rate", "0bps"),
                    "fp_tx_rate": entry.get("fp-tx-rate", "0bps"),
                },
                tags={
                    "collector": "traffic",
                    "interface": name,
                },
            )
            events.append(event)

        logger.debug(
            "Collected %d traffic events", len(events)
        )
        return events

    def _parse_rate(self, rate_str: str) -> int:
        rate_str = rate_str.strip().lower()
        if not rate_str or rate_str == "0bps":
            return 0

        multipliers = {
            "gbps": 1000000000,
            "mbps": 1000000,
            "kbps": 1000,
            "bps": 1,
        }

        for suffix, mult in multipliers.items():
            if rate_str.endswith(suffix):
                num_part = rate_str[: -len(suffix)]
                try:
                    return int(float(num_part) * mult)
                except ValueError:
                    return 0

        try:
            return int(float(rate_str))
        except ValueError:
            return 0
