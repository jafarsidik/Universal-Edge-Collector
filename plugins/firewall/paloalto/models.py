"""Palo Alto data models."""

from pydantic import BaseModel


class PaloAltoTrafficLog(BaseModel):
    """Palo Alto traffic log entry."""

    timestamp: str = ""
    src_ip: str = ""
    dst_ip: str = ""
    src_port: int = 0
    dst_port: int = 0
    protocol: str = ""
    action: str = ""
    bytes_sent: int = 0
    bytes_received: int = 0
    rule: str = ""
    zone_src: str = ""
    zone_dst: str = ""
