"""Firewall rules collector - rule hit counters."""

import logging
from typing import Any

from plugins.firewall.mikrotik.collectors.base import BaseCollector

logger = logging.getLogger(__name__)


class FirewallCollector(BaseCollector):
    """Collects firewall rule statistics from MikroTik."""

    @property
    def collector_name(self) -> str:
        return "firewall"

    def collect(self, client: Any) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []
        events.extend(self._collect_filter_rules(client))
        events.extend(self._collect_nat_rules(client))
        return events

    def _collect_filter_rules(
        self, client: Any
    ) -> list[dict[str, Any]]:
        try:
            rules = client.command(
                "/ip firewall filter print detail"
            )
        except Exception as e:
            logger.error("Failed to collect filter rules: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for rule in rules:
            event = self._make_event(
                event_type="firewall_rule",
                data={
                    "table": "filter",
                    "chain": rule.get("chain", ""),
                    "action": rule.get("action", ""),
                    "protocol": rule.get("protocol", ""),
                    "src_address": rule.get("src-address", ""),
                    "dst_address": rule.get("dst-address", ""),
                    "src_port": rule.get("src-port", ""),
                    "dst_port": rule.get("dst-port", ""),
                    "in_interface": rule.get("in-interface", ""),
                    "out_interface": rule.get("out-interface", ""),
                    "bytes": self._safe_int(rule.get("bytes", 0)),
                    "packets": self._safe_int(
                        rule.get("packets", 0)
                    ),
                    "counter": self._safe_int(
                        rule.get("counter", 0)
                    ),
                    "disabled": rule.get("disabled", "false"),
                    "comment": rule.get("comment", ""),
                },
                tags={
                    "collector": "firewall",
                    "chain": rule.get("chain", ""),
                    "table": "filter",
                },
            )
            events.append(event)

        return events

    def _collect_nat_rules(
        self, client: Any
    ) -> list[dict[str, Any]]:
        try:
            rules = client.command(
                "/ip firewall nat print detail"
            )
        except Exception as e:
            logger.error("Failed to collect NAT rules: %s", e)
            return []

        events: list[dict[str, Any]] = []
        for rule in rules:
            event = self._make_event(
                event_type="firewall_rule",
                data={
                    "table": "nat",
                    "chain": rule.get("chain", ""),
                    "action": rule.get("action", ""),
                    "protocol": rule.get("protocol", ""),
                    "src_address": rule.get("src-address", ""),
                    "dst_address": rule.get("dst-address", ""),
                    "to_addresses": rule.get("to-addresses", ""),
                    "to_ports": rule.get("to-ports", ""),
                    "in_interface": rule.get("in-interface", ""),
                    "out_interface": rule.get("out-interface", ""),
                    "bytes": self._safe_int(rule.get("bytes", 0)),
                    "packets": self._safe_int(
                        rule.get("packets", 0)
                    ),
                    "counter": self._safe_int(
                        rule.get("counter", 0)
                    ),
                    "disabled": rule.get("disabled", "false"),
                    "comment": rule.get("comment", ""),
                },
                tags={
                    "collector": "firewall",
                    "chain": rule.get("chain", ""),
                    "table": "nat",
                },
            )
            events.append(event)

        return events
