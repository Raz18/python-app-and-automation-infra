import httpx

from core.http_client import HttpClient


class HealthClient:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def get_health(self) -> httpx.Response:
        return self._http.get("/api/v1/health")
