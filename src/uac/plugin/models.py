"""Telemetry data models - normalized format for all collected data."""

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class Severity(StrEnum):
    """Event severity levels."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class TelemetryEvent(BaseModel):
    """Normalized telemetry event accepted by cloud platform.

    All plugins must convert their raw data into this format.
    The cloud platform only knows about this schema, not vendor details.
    """

    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source_type: str = Field(
        ..., description="Plugin category: firewall, network, server, etc."
    )
    source_vendor: str = Field(
        ..., description="Vendor name: fortigate, paloalto, etc."
    )
    source_id: str = Field(
        ..., description="Unique identifier of the source device"
    )
    event_type: str = Field(
        ..., description="Type of event: traffic, log, metric, alert"
    )
    severity: Severity = Field(default=Severity.INFO)
    data: dict[str, Any] = Field(
        default_factory=dict, description="Normalized event payload"
    )
    tags: dict[str, str] = Field(
        default_factory=dict, description="Additional metadata tags"
    )

    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}


class TelemetryBatch(BaseModel):
    """Batch of telemetry events for transport."""

    collector_id: str
    tenant_id: str
    events: list[TelemetryEvent] = Field(default_factory=list)
    batch_id: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
