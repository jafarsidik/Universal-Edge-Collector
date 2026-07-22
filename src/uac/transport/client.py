from typing import Any

import httpx

from uac.transport.exception import (
    TransportConnectionError,
    TransportRequestError,
)


class TransportClient:

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(timeout=30)

    def post(
        self,
        endpoint: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.client.post(url, json=payload)
        except httpx.RequestError as e:
            raise TransportConnectionError(str(e))
        if response.status_code >= 400:
            raise TransportRequestError(response.text)
        result: dict[str, Any] = response.json()
        return result

    def get(
        self,
        endpoint: str,
    ) -> dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.client.get(url)
        except httpx.RequestError as e:
            raise TransportConnectionError(str(e))
        if response.status_code >= 400:
            raise TransportRequestError(response.text)
        result2: dict[str, Any] = response.json()
        return result2

    def close(self) -> None:
        self.client.close()
