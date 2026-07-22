"""SSH CLI protocol client for MikroTik RouterOS."""

import logging
from typing import Any

logger = logging.getLogger(__name__)

DEFAULT_SSH_PORT = 22


class SSHError(Exception):
    """SSH client error."""


class SSHClient:
    """MikroTik SSH CLI client using paramiko."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        port: int = DEFAULT_SSH_PORT,
        timeout: int = 10,
    ) -> None:
        self._host = host
        self._username = username
        self._password = password
        self._port = port
        self._timeout = timeout
        self._client: Any = None
        self._connected = False

    def connect(self) -> bool:
        try:
            import paramiko
        except ImportError:
            raise SSHError(
                "paramiko package not installed. "
                "Install with: pip install paramiko"
            )

        try:
            self._client = paramiko.SSHClient()
            self._client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self._client.connect(
                self._host,
                port=self._port,
                username=self._username,
                password=self._password,
                timeout=self._timeout,
                look_for_keys=False,
                allow_agent=False,
            )
            self._connected = True
            logger.info(
                "Connected to MikroTik SSH at %s:%d",
                self._host,
                self._port,
            )
            return True
        except Exception as e:
            logger.error("SSH connection failed: %s", e)
            self._connected = False
            return False

    def command(self, cmd: str) -> list[dict[str, Any]]:
        if not self._connected or not self._client:
            raise SSHError("Not connected")

        try:
            _, stdout, stderr = self._client.exec_command(
                cmd, timeout=self._timeout
            )
            output = stdout.read().decode("utf-8", errors="replace")
            exit_code = stdout.channel.recv_exit_status()

            if exit_code != 0:
                err = stderr.read().decode("utf-8", errors="replace")
                logger.warning(
                    "SSH command '%s' returned exit %d: %s",
                    cmd,
                    exit_code,
                    err.strip(),
                )

            return self._parse_output(output)
        except Exception as e:
            logger.error("SSH command failed '%s': %s", cmd, e)
            raise SSHError(f"Command failed: {e}") from e

    def _parse_output(self, output: str) -> list[dict[str, Any]]:
        lines = output.strip().split("\n")
        if len(lines) < 2:
            return []

        rows: list[dict[str, Any]] = []
        header_line = lines[0]
        if not header_line.strip():
            return []

        headers = self._parse_row(header_line)

        for line in lines[1:]:
            if not line.strip():
                continue
            values = self._parse_row(line)
            row: dict[str, Any] = {}
            for i, header in enumerate(headers):
                key = header.strip().lower().replace(" ", "_")
                row[key] = values[i] if i < len(values) else ""
            rows.append(row)

        return rows

    def _parse_row(self, line: str) -> list[str]:
        parts: list[str] = []
        current = ""
        in_value = False

        for ch in line:
            if ch == " " and not in_value:
                if current:
                    parts.append(current)
                    current = ""
            else:
                in_value = True
                if ch == " ":
                    current += ch
                else:
                    if current and not current.endswith(" "):
                        parts.append(current)
                        current = ""
                    current = ch
                    in_value = False

        if current:
            parts.append(current)

        cleaned: list[str] = []
        for part in parts:
            part = part.strip()
            if part:
                cleaned.append(part)

        return cleaned

    def close(self) -> None:
        if self._client:
            try:
                self._client.close()
            except Exception:
                pass
            self._connected = False
            logger.debug("SSH connection closed")

    @property
    def is_connected(self) -> bool:
        return self._connected

    def __repr__(self) -> str:
        return f"<SSHClient host={self._host!r}>"
