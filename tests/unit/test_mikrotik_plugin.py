"""Unit tests for MikroTik plugin."""

from unittest.mock import MagicMock

import pytest

from plugins.firewall.mikrotik.client import (
    MikroTikClient,
    MikroTikClientError,
)
from plugins.firewall.mikrotik.collectors.dhcp import (
    DHCPLeasesCollector,
)
from plugins.firewall.mikrotik.collectors.firewall import (
    FirewallCollector,
)
from plugins.firewall.mikrotik.collectors.health import HealthCollector
from plugins.firewall.mikrotik.collectors.interface import (
    InterfaceCollector,
)
from plugins.firewall.mikrotik.collectors.routes import RoutesCollector
from plugins.firewall.mikrotik.collectors.system import SystemCollector
from plugins.firewall.mikrotik.collectors.traffic import TrafficCollector
from plugins.firewall.mikrotik.collectors.wireless import WirelessCollector
from plugins.firewall.mikrotik.plugin import (
    COLLECTOR_MAP,
    Plugin,
)

# ── Plugin tests ────────────────────────────────────────────


class TestPlugin:
    def test_plugin_name(self):
        p = Plugin()
        assert p.name == "mikrotik"

    def test_plugin_vendor(self):
        p = Plugin()
        assert p.vendor == "mikrotik"

    def test_plugin_category(self):
        p = Plugin()
        assert p.category == "firewall"

    def test_plugin_version(self):
        p = Plugin()
        assert p.version == "0.1.0"

    def test_collector_map_has_all_collectors(self):
        expected = [
            "interface",
            "system",
            "health",
            "dhcp",
            "firewall",
            "routes",
            "wireless",
            "traffic",
        ]
        assert list(COLLECTOR_MAP.keys()) == expected

    def test_configure_creates_client_and_collectors(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
                "protocol": "api",
                "enabled_collectors": ["system", "interface"],
            }
        )
        assert p._client is not None
        assert len(p._collectors) == 2
        names = [c.collector_name for c in p._collectors]
        assert "system" in names
        assert "interface" in names

    def test_configure_defaults_to_all_collectors(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
            }
        )
        assert len(p._collectors) == len(COLLECTOR_MAP)

    def test_configure_ignores_unknown_collectors(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
                "enabled_collectors": ["nonexistent", "system"],
            }
        )
        assert len(p._collectors) == 1

    def test_collect_returns_empty_when_not_connected(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
            }
        )
        result = p.collect()
        assert result == []

    def test_collect_calls_collectors_when_connected(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
                "enabled_collectors": ["system"],
            }
        )
        p._client = MagicMock()
        p._client.is_connected = True
        p._collectors[0].collect = MagicMock(
            return_value=[{"event": "test"}]
        )

        result = p.collect()
        assert len(result) == 1
        assert result[0]["event"] == "test"

    def test_collect_handles_collector_exception(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
                "enabled_collectors": ["system", "interface"],
            }
        )
        p._client = MagicMock()
        p._client.is_connected = True
        p._collectors[0].collect = MagicMock(
            side_effect=Exception("fail")
        )
        p._collectors[1].collect = MagicMock(
            return_value=[{"event": "ok"}]
        )

        result = p.collect()
        assert len(result) == 1

    def test_health_check_connected(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
            }
        )
        p._client = MagicMock()
        p._client.is_connected = True
        assert p.health_check() is True

    def test_health_check_no_client(self):
        p = Plugin()
        assert p.health_check() is False

    def test_stop_closes_client(self):
        p = Plugin()
        p.configure(
            {
                "host": "192.168.1.1",
                "device_id": "DEV-001",
                "username": "admin",
                "password": "secret",
            }
        )
        p._client = MagicMock()
        p.stop()
        p._client.close.assert_called_once()


# ── MikroTikClient tests ────────────────────────────────────


class TestMikroTikClient:
    def test_client_repr(self):
        c = MikroTikClient(
            host="10.0.0.1", username="admin", password="x"
        )
        assert "10.0.0.1" in repr(c)

    def test_client_not_connected_by_default(self):
        c = MikroTikClient(
            host="10.0.0.1", username="admin", password="x"
        )
        assert c.is_connected is False
        assert c.active_protocol == ""

    def test_command_raises_when_not_connected(self):
        c = MikroTikClient(
            host="10.0.0.1", username="admin", password="x"
        )
        with pytest.raises(MikroTikClientError):
            c.command("/system resource print")

    def test_close_noop_when_not_connected(self):
        c = MikroTikClient(
            host="10.0.0.1", username="admin", password="x"
        )
        c.close()
        assert c.is_connected is False


# ── BaseCollector tests ─────────────────────────────────────


class TestBaseCollector:
    def test_make_event_structure(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        event = c._make_event(
            event_type="test_event", data={"key": "val"}
        )
        assert event["event_type"] == "test_event"
        assert event["source_type"] == "firewall"
        assert event["source_vendor"] == "mikrotik"
        assert event["source_id"] == "DEV-001"
        assert event["severity"] == "info"
        assert event["data"]["key"] == "val"
        assert "timestamp" in event

    def test_safe_int_valid(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c._safe_int("123") == 123
        assert c._safe_int(456) == 456

    def test_safe_int_invalid(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c._safe_int("abc") == 0
        assert c._safe_int("abc", default=-1) == -1
        assert c._safe_int(None) == 0

    def test_safe_float_valid(self):
        c = HealthCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c._safe_float("3.14") == 3.14

    def test_safe_float_invalid(self):
        c = HealthCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c._safe_float("abc") == 0.0
        assert c._safe_float("abc", default=-1.0) == -1.0


# ── InterfaceCollector tests ────────────────────────────────


class TestInterfaceCollector:
    def test_collector_name(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "interface"

    def test_collect_returns_events(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = [
            {
                "name": "ether1",
                "type": "ether",
                "status": "up",
                "mac-address": "AA:BB:CC:DD:EE:FF",
                "actual-mtu": "1500",
                "rx-byte": "12345",
                "tx-byte": "54321",
                "rx-packet": "100",
                "tx-packet": "200",
                "rx-error": "0",
                "tx-error": "0",
                "rx-drop": "0",
                "tx-drop": "0",
                "link-downs": "0",
            },
            {"name": "lo", "type": "loopback", "status": "up"},
        ]
        events = c.collect(client)
        assert len(events) == 1
        assert events[0]["data"]["interface"] == "ether1"
        assert events[0]["data"]["rx_bytes"] == 12345

    def test_collect_empty(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = []
        events = c.collect(client)
        assert events == []

    def test_collect_handles_exception(self):
        c = InterfaceCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.side_effect = Exception("timeout")
        events = c.collect(client)
        assert events == []


# ── SystemCollector tests ───────────────────────────────────


class TestSystemCollector:
    def test_collector_name(self):
        c = SystemCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "system"

    def test_collect_resource_and_identity(self):
        c = SystemCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.side_effect = [
            [
                {
                    "cpu-count": "4",
                    "cpu-frequency": "1200",
                    "cpu-load": "15",
                    "total-memory": "256000000",
                    "free-memory": "128000000",
                    "total-hdd-space": "1024000000",
                    "free-hdd-space": "512000000",
                    "uptime": "1d2h3m",
                    "version": "7.12",
                    "build-time": "2024-01-01",
                    "factory-software": "",
                    "architecture-name": "x86",
                    "board-name": "RB4011",
                }
            ],
            [{"name": "MikroTik-Router"}],
        ]
        events = c.collect(client)
        assert len(events) == 2
        types = [e["event_type"] for e in events]
        assert "system_resource" in types
        assert "system_identity" in types


# ── FirewallCollector tests ─────────────────────────────────


class TestFirewallCollector:
    def test_collector_name(self):
        c = FirewallCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "firewall"

    def test_collect_filter_and_nat(self):
        c = FirewallCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.side_effect = [
            [
                {
                    "chain": "forward",
                    "action": "accept",
                    "protocol": "tcp",
                    "src-address": "",
                    "dst-address": "",
                    "src-port": "",
                    "dst-port": "80",
                    "in-interface": "ether1",
                    "out-interface": "ether2",
                    "bytes": "1024",
                    "packets": "10",
                    "counter": "10",
                    "disabled": "false",
                    "comment": "allow http",
                }
            ],
            [
                {
                    "chain": "srcnat",
                    "action": "masquerade",
                    "protocol": "",
                    "src-address": "192.168.1.0/24",
                    "dst-address": "",
                    "to-addresses": "",
                    "to-ports": "",
                    "in-interface": "ether1",
                    "out-interface": "ether2",
                    "bytes": "2048",
                    "packets": "20",
                    "counter": "20",
                    "disabled": "false",
                    "comment": "nat",
                }
            ],
        ]
        events = c.collect(client)
        assert len(events) == 2
        tables = [e["data"]["table"] for e in events]
        assert "filter" in tables
        assert "nat" in tables


# ── HealthCollector tests ───────────────────────────────────


class TestHealthCollector:
    def test_collector_name(self):
        c = HealthCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "health"

    def test_collect_health_data(self):
        c = HealthCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = [
            {"voltage": "23.4", "temperature": "42.5"}
        ]
        events = c.collect(client)
        assert len(events) == 1
        assert events[0]["data"]["voltage"] == 23.4
        assert events[0]["data"]["temperature"] == 42.5

    def test_collect_empty(self):
        c = HealthCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = []
        events = c.collect(client)
        assert events == []


# ── DHCPLeasesCollector tests ──────────────────────────────


class TestDHCPLeasesCollector:
    def test_collector_name(self):
        c = DHCPLeasesCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "dhcp"

    def test_collect_leases(self):
        c = DHCPLeasesCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = [
            {
                "address": "192.168.1.100",
                "mac-address": "AA:BB:CC:DD:EE:FF",
                "host-name": "laptop",
                "status": "bound",
                "server": "dhcp1",
                "active-address": "192.168.1.100",
                "active-mac-address": "AA:BB:CC:DD:EE:FF",
                "expires": "1d",
                "dynamic": "true",
            }
        ]
        events = c.collect(client)
        assert len(events) == 1
        assert events[0]["data"]["address"] == "192.168.1.100"
        assert events[0]["data"]["hostname"] == "laptop"


# ── RoutesCollector tests ──────────────────────────────────


class TestRoutesCollector:
    def test_collector_name(self):
        c = RoutesCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "routes"

    def test_collect_routes(self):
        c = RoutesCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = [
            {
                "dst-address": "0.0.0.0/0",
                "gateway": "10.0.0.1",
                "distance": "1",
                "scope": "30",
                "target-scope": "10",
                "type": "unicast",
                "active": "true",
                "static": "true",
                "routing-mark": "",
                "comment": "",
            }
        ]
        events = c.collect(client)
        assert len(events) == 1
        assert events[0]["data"]["is_default"] is True
        assert events[0]["data"]["gateway"] == "10.0.0.1"


# ── TrafficCollector tests ─────────────────────────────────


class TestTrafficCollector:
    def test_collector_name(self):
        c = TrafficCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "traffic"

    def test_collect_traffic(self):
        c = TrafficCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.return_value = [
            {
                "name": "ether1",
                "rx-rate": "10Mbps",
                "tx-rate": "5Mbps",
                "rx-byte": "1000",
                "tx-byte": "500",
                "fp-rx-rate": "10Mbps",
                "fp-tx-rate": "5Mbps",
            }
        ]
        events = c.collect(client)
        assert len(events) == 1
        assert events[0]["data"]["rx_rate_bps"] == 10000000
        assert events[0]["data"]["tx_rate_bps"] == 5000000

    def test_parse_rate_bps(self):
        c = TrafficCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c._parse_rate("100bps") == 100
        assert c._parse_rate("1kbps") == 1000
        assert c._parse_rate("5Mbps") == 5000000
        assert c._parse_rate("1Gbps") == 1000000000
        assert c._parse_rate("0bps") == 0
        assert c._parse_rate("invalid") == 0
        assert c._parse_rate("") == 0


# ── WirelessCollector tests ────────────────────────────────


class TestWirelessCollector:
    def test_collector_name(self):
        c = WirelessCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        assert c.collector_name == "wireless"

    def test_collect_wireless(self):
        c = WirelessCollector(
            device_id="DEV-001", host="10.0.0.1"
        )
        client = MagicMock()
        client.command.side_effect = [
            [
                {
                    "name": "wlan1",
                    "ssid": "MyNetwork",
                    "frequency": "2412",
                    "band": "2ghz-b",
                    "channel-width": "20mhz",
                    "mode": "ap-bridge",
                    "status": "running",
                    "client-count": "3",
                    "noise-floor": "-95",
                    "tx-rate": "",
                    "rx-rate": "",
                }
            ],
            [
                {
                    "interface": "wlan1",
                    "mac-address": "11:22:33:44:55:66",
                    "signal-strength": "-55",
                    "signal-to-noise": "40",
                    "tx-rate": "54Mbps",
                    "rx-rate": "54Mbps",
                    "uptime": "1h2m",
                    "last-activity": "0s",
                }
            ],
        ]
        events = c.collect(client)
        assert len(events) == 2
        types = [e["event_type"] for e in events]
        assert "wireless_interface" in types
        assert "wireless_client" in types
