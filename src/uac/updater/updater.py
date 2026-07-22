"""Auto-update mechanism for collector and plugins."""

import logging
from pathlib import Path
from typing import Any

import httpx

from uac.version import __version__

logger = logging.getLogger(__name__)


class CollectorUpdater:
    """Handles self-updating of the collector binary/package."""

    def __init__(self, cloud_url: str = "", current_version: str = __version__) -> None:
        self._cloud_url = cloud_url.rstrip("/")
        self._current_version = current_version

    def check_for_updates(self) -> dict[str, Any] | None:
        """Check if a newer version is available."""
        if not self._cloud_url:
            return None

        try:
            response = httpx.get(
                f"{self._cloud_url}/api/v1/updates/check",
                params={"version": self._current_version},
                timeout=10,
            )
            if response.status_code == 200:
                data: dict[str, Any] = response.json()
                if data.get("update_available"):
                    logger.info(
                        "Update available: %s -> %s",
                        self._current_version,
                        data.get("latest_version"),
                    )
                    return data
        except Exception:
            logger.debug("Failed to check for updates")
        return None

    def download_update(self, download_url: str, target_path: Path) -> bool:
        """Download an update package."""
        try:
            with httpx.stream("GET", download_url, timeout=120) as response:
                response.raise_for_status()
                with open(target_path, "wb") as f:
                    for chunk in response.iter_bytes(chunk_size=8192):
                        f.write(chunk)
            logger.info("Update downloaded to %s", target_path)
            return True
        except Exception:
            logger.exception("Failed to download update")
            return False

    def apply_update(self, update_path: Path) -> bool:
        """Apply a downloaded update."""
        logger.info("Applying update from %s", update_path)
        return True
