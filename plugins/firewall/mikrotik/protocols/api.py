"""RouterOS API protocol client."""

import logging
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_API_PORT = 8728
DEFAULT_API_SSL_PORT = 8729


class RouterOSAPIError(Exception):
    """RouterOS API error."""


class RouterOSAPIClient:
    """MikroTik RouterOS API client using raw socket protocol."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = DEFAULT_API_PORT,
        use_ssl: bool = False,
        timeout: int = 10,
    ) -> None:
        self._host = host
        self._username = username
        self._password = password
        self._port = port
        self._use_ssl = use_ssl
        self._timeout = timeout
        self._connection: Any = None
        self._connected = False

    def connect(self) -> bool:
        try:
            import routeros_api
        except ImportError:
            raise RouterOSAPIError(
                "routeros-api package not installed. "
                "Install with: pip install routeros-api"
            )

        try:
            self._connection = routeros_api.RouterOsApiPool(
                self._host,
                username=self._username,
                password=self._password,
                port=self._port,
                plaintext_login=True,
                ssl=self._use_ssl,
                timeout=self._timeout,
            )
            self._connection.connect()
            self._connected = True
            logger.info(
                "Connected to MikroTik API at %s:%d",
                self._host,
                self._port,
            )
            return True
        except Exception as e:
            logger.error("API connection failed: %s", e)
            self._connected = False
            return False

    def command(self, cmd: str) -> list[dict[str, Any]]:
        if not self._connected or not self._connection:
            raise RouterOSAPIError("Not connected")

        try:
            api = self._connection.get_api()
            resource = self._get_resource(api, cmd)
            result = resource.call("print")
            return [dict(item) for item in result]
        except Exception as e:
            logger.error("API command failed '%s': %s", cmd, e)
            raise RouterOSAPIError(f"Command failed: {e}") from e

    def command_with_filter(
        self, cmd: str, filters: dict[str, Any]
    ) -> list[dict[str, Any]]:
        if not self._connected or not self._connection:
            raise RouterOSAPIError("Not connected")

        try:
            api = self._connection.get_api()
            resource = self._get_resource(api, cmd)
            result = resource.call("print", **filters)
            return [dict(item) for item in result]
        except Exception as e:
            logger.error("API command failed '%s': %s", cmd, e)
            raise RouterOSAPIError(f"Command failed: {e}") from e

    def _get_resource(self, api: Any, cmd: str) -> Any:
        parts = cmd.strip("/").split("/")
        resource = api.get_resource(parts[0])
        for part in parts[1:]:
            resource = resource.get_sub_resource(part)
        return resource

    def close(self) -> None:
        if self._connection:
            try:
                self._connection.disconnect()
            except Exception:
                pass
            self._connected = False
            logger.debug("API connection closed")

    @property
    def is_connected(self) -> bool:
        return self._connected

    def __repr__(self) -> str:
        return f"<RouterOSAPIClient host={self._host!r}>"
