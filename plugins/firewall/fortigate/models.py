"""FortiGate data models."""

from pydantic import BaseModel


class FortiGateTrafficLog(BaseModel):
    """FortiGate traffic log entry."""

    timestamp: str = ""
    src_ip: str = ""
    dst_ip: str = ""
    src_port: int = 0
    dst_port: int = 0
    protocol: str = ""
    action: str = ""
    bytes_sent: int = 0
    bytes_received: int = 0
    duration: int = 0
    policy_id: int = 0
    interface: str = ""


class FortiGateSystemStatus(BaseModel):
    """FortiGate system status."""

    hostname: str = ""
    version: str = ""
    model: str = ""
    serial: str = ""
    uptime: int = 0
    cpu_usage: float = 0.0
    memory_usage: float = 0.0


class FortiGateVPNTunnel(BaseModel):
    """FortiGate VPN tunnel status."""

    name: str = ""
    status: str = ""
    gateway: str = ""
    bytes_sent: int = 0
    bytes_received: int = 0
    tunnel_type: str = ""
