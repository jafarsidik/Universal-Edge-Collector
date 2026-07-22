"""Registry client - communicates with cloud platform for enrollment."""

import platform
from typing import Any

from uac.transport.client import TransportClient
from uac.version import __version__


class RegistryClient:

    def __init__(self, cloud_url: str) -> None:
        self.transport = TransportClient(cloud_url)

    def enroll(self, token: str) -> dict[str, Any]:
        return self.transport.post(
            "/api/v1/enroll",
            {
                "token": token,
                "hostname": platform.node(),
                "platform": platform.system(),
                "python_version": platform.python_version(),
                "collector_version": __version__,
            },
        )

    def deregister(self, collector_id: str) -> dict[str, Any]:
        return self.transport.post(
            "/api/v1/deregister",
            {"collector_id": collector_id},
        )
