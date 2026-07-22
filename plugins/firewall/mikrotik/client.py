"""MikroTik client abstraction - supports API and SSH protocols."""

import logging
from typing import Any

from plugins.firewall.mikrotik.protocols.api import (
    RouterOSAPIClient,
    RouterOSAPIError,
)
from plugins.firewall.mikrotik.protocols.ssh import SSHClient, SSHError

logger = logging.getLogger(__name__)


class MikroTikClientError(Exception):
    """MikroTik client error."""


class MikroTikClient:
    """Generic MikroTik client supporting API and SSH protocols.

    Auto-falls back from API to SSH if primary protocol fails.
    Credentials are held in memory only (never written to disk).
    """

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        protocol: str = "api",
        port: int | None = None,
        timeout: int = 10,
    ) -> None:
        self._host = host
        self._username = username
        self._password = password
        self._protocol = protocol
        self._port = port
        self._timeout = timeout
        self._api_client: RouterOSAPIClient | None = None
        self._ssh_client: SSHClient | None = None
        self._active_protocol: str = ""

    def connect(self) -> bool:
        if self._protocol == "api":
            return self._connect_api(fallback=True)
        return self._connect_ssh(fallback=True)

    def _connect_api(self, fallback: bool = False) -> bool:
        port = self._port or 8728
        self._api_client = RouterOSAPIClient(
            host=self._host,
            username=self._username,
            password=self._password,
            port=port,
            timeout=self._timeout,
        )
        try:
            if self._api_client.connect():
                self._active_protocol = "api"
                return True
        except (RouterOSAPIError, Exception) as e:
            logger.warning("API connection failed: %s", e)

        if fallback:
            logger.info("Falling back to SSH")
            return self._connect_ssh(fallback=False)
        return False

    def _connect_ssh(self, fallback: bool = False) -> bool:
        port = self._port or 22
        self._ssh_client = SSHClient(
            host=self._host,
            username=self._username,
            password=self._password,
            port=port,
            timeout=self._timeout,
        )
        try:
            if self._ssh_client.connect():
                self._active_protocol = "ssh"
                return True
        except (SSHError, Exception) as e:
            logger.warning("SSH connection failed: %s", e)

        if fallback and self._protocol == "ssh":
            logger.info("Falling back to API")
            return self._connect_api(fallback=False)
        return False

    def command(self, cmd: str) -> list[dict[str, Any]]:
        if self._active_protocol == "api" and self._api_client:
            return self._api_client.command(cmd)
        if self._ssh_client:
            return self._ssh_client.command(cmd)
        raise MikroTikClientError("No active connection")

    def command_with_filter(
        self, cmd: str, filters: dict[str, Any] | None = None
    ) -> list[dict[str, Any]]:
        if self._active_protocol == "api" and self._api_client:
            if filters:
                return self._api_client.command_with_filter(cmd, filters)
            return self._api_client.command(cmd)
        if self._ssh_client:
            return self._ssh_client.command(cmd)
        raise MikroTikClientError("No active connection")

    def close(self) -> None:
        if self._api_client:
            self._api_client.close()
        if self._ssh_client:
            self._ssh_client.close()
        self._active_protocol = ""

    @property
    def is_connected(self) -> bool:
        if self._active_protocol == "api" and self._api_client:
            return self._api_client.is_connected
        if self._ssh_client:
            return self._ssh_client.is_connected
        return False

    @property
    def active_protocol(self) -> str:
        return self._active_protocol

    def __repr__(self) -> str:
        return (
            f"<MikroTikClient host={self._host!r} "
            f"protocol={self._active_protocol!r}>"
        )
