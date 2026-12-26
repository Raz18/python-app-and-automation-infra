import httpx

from core.http_client import HttpClient


class UsersClient:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def list_users(self) -> httpx.Response:
        return self._http.get("/api/v1/users")

    def change_role(self, user_id: int, role: str) -> httpx.Response:
        return self._http.put(f"/api/v1/users/{user_id}/role", json={"role": role})

    def deactivate(self, user_id: int) -> httpx.Response:
        return self._http.post(f"/api/v1/users/{user_id}/deactivate")
