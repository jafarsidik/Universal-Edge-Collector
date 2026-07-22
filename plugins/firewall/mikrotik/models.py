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
