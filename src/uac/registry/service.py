from typing import Any

from uac.config.manager import ConfigManager
from uac.registry.client import RegistryClient


class RegistryService:

    def __init__(self) -> None:
        self.config_manager = ConfigManager()

    def enroll(self, cloud_url: str, token: str) -> dict[str, Any]:
        client = RegistryClient(cloud_url)
        result = client.enroll(token)
        config = self.config_manager.load()
        config.cloud_url = cloud_url
        config.enrollment_token = token
        config.collector_id = result["collector_id"]
        config.jwt_token = result.get("jwt_token", "")
        self.config_manager.save(config)
        return result

    def deregister(self) -> dict[str, Any] | None:
        """Deregister collector from cloud and clear local config."""
        config = self.config_manager.load()
        if not config.collector_id or not config.cloud_url:
            return None

        client = RegistryClient(config.cloud_url)
        try:
            result = client.deregister(config.collector_id)
        except Exception:
            result = {"error": "cloud_deregister_failed"}

        config.collector_id = ""
        config.jwt_token = ""
        config.cloud_url = ""
        config.enrollment_token = ""
        self.config_manager.save(config)

        return result
