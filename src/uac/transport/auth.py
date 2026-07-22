"""JWT and token-based authentication for cloud communication."""

import logging
import time

logger = logging.getLogger(__name__)


class TokenManager:
    """Manages authentication tokens for cloud API access."""

    def __init__(self) -> None:
        self._access_token: str = ""
        self._refresh_token: str = ""
        self._expires_at: float = 0.0

    def set_tokens(
        self,
        access_token: str,
        refresh_token: str = "",
        expires_in: int = 3600,
    ) -> None:
        """Set authentication tokens."""
        self._access_token = access_token
        self._refresh_token = refresh_token
        self._expires_at = time.time() + expires_in
        logger.debug("Authentication tokens updated")

    def get_access_token(self) -> str:
        """Get the current access token."""
        if self.is_expired():
            logger.warning("Access token expired")
        return self._access_token

    def is_expired(self) -> bool:
        """Check if the access token has expired."""
        return time.time() >= self._expires_at

    def get_headers(self) -> dict[str, str]:
        """Get authorization headers for HTTP requests."""
        token = self.get_access_token()
        if not token:
            return {}
        return {"Authorization": f"Bearer {token}"}

    def clear(self) -> None:
        """Clear all tokens."""
        self._access_token = ""
        self._refresh_token = ""
        self._expires_at = 0.0
