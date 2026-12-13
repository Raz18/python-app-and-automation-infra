from typing import Any

import httpx

from core.logger import get_logger

log = get_logger("http")


class HttpClient:
    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout_seconds)

    def request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        response = self._client.request(method, path, **kwargs)
        elapsed_ms = response.elapsed.total_seconds() * 1000
        log.info("%s %s -> %s (%.0f ms)", method, path, response.status_code, elapsed_ms)
        return response

    def get(self, path: str, **kwargs: Any) -> httpx.Response:
        return self.request("GET", path, **kwargs)

    def close(self) -> None:
        self._client.close()
