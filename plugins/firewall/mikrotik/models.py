"""MikroTik data models."""

from pydantic import BaseModel


class MikroTikTrafficLog(BaseModel):
    """MikroTik traffic log entry."""

    timestamp: str = ""
    src_address: str = ""
    dst_address: str = ""
    src_port: int = 0
    dst_port: int = 0
    protocol: str = ""
    action: str = ""
    bytes: int = 0
    chain: str = ""
    interface: str = ""


class MikroTikSystemResource(BaseModel):
    """MikroTik system resource data."""

    cpu_count: int = 0
    cpu_frequency: int = 0
    cpu_load: int = 0
    total_memory: int = 0
    free_memory: int = 0
    total_hdd_space: int = 0
    free_hdd_space: int = 0
    uptime: str = ""
    version: str = ""
    board_name: str = ""


class MikroTikInterface(BaseModel):
    """MikroTik interface stats."""

    name: str = ""
    status: str = ""
    rx_bytes: int = 0
    tx_bytes: int = 0
    rx_packets: int = 0
    tx_packets: int = 0
    rx_errors: int = 0
    tx_errors: int = 0


class MikroTikHealth(BaseModel):
    """MikroTik health data."""

    voltage: float = 0.0
    temperature: float = 0.0
    fan_speed1: int = 0
    fan_speed2: int = 0


class MikroTikDHCPLease(BaseModel):
    """MikroTik DHCP lease."""

    address: str = ""
    mac_address: str = ""
    hostname: str = ""
    status: str = ""


class MikroTikFirewallRule(BaseModel):
    """MikroTik firewall rule stats."""

    chain: str = ""
    action: str = ""
    bytes: int = 0
    packets: int = 0
    disabled: str = "false"


class MikroTikRoute(BaseModel):
    """MikroTik route entry."""

    dst_address: str = ""
    gateway: str = ""
    distance: int = 0
    is_active: str = "false"
    is_default: bool = False


class MikroTikWirelessClient(BaseModel):
    """MikroTik wireless client."""

    interface: str = ""
    mac_address: str = ""
    signal_strength: int = 0
    signal_to_noise: int = 0


class DeviceConfig(BaseModel):
    """Device configuration pushed from cloud."""

    device_id: str = ""
    name: str = ""
    ip_address: str = ""
    vendor: str = ""
    protocol: str = "api"
    port: int | None = None
    username: str = ""
    password: str = ""
    enabled_collectors: list[str] = []
    polling_interval: int = 60
