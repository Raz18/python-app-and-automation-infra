import httpx

from core.http_client import HttpClient


class AuthClient:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def register(self, username: str, password: str, **extra: str) -> httpx.Response:
        body = {"username": username, "password": password, **extra}
        return self._http.post("/api/v1/auth/register", json=body)

    def login(self, username: str, password: str) -> httpx.Response:
        body = {"username": username, "password": password}
        return self._http.post("/api/v1/auth/login", json=body)

    def refresh(self, refresh_token: str | None = None) -> httpx.Response:
        body = {"refresh_token": refresh_token} if refresh_token else {}
        return self._http.post("/api/v1/auth/refresh", json=body)

    def logout(self) -> httpx.Response:
        return self._http.post("/api/v1/auth/logout")

    def me(self) -> httpx.Response:
        return self._http.get("/api/v1/auth/me")
