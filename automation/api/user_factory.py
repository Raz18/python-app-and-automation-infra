from dataclasses import dataclass, field
from uuid import uuid4

from api.auth_client import AuthClient
from api.models import Role, UserResponse
from api.users_client import UsersClient


@dataclass(frozen=True)
class NewUser:
    username: str = field(default_factory=lambda: f"user-{uuid4().hex[:12]}")
    password: str = field(default="correct-password", repr=False)


@dataclass(frozen=True)
class RegisteredUser(NewUser):
    id: int = 0


class UserFactory:
    """Creates users through the public API, with unique names so workers never collide."""

    def __init__(self, auth: AuthClient, admin: UsersClient) -> None:
        self._auth = auth
        self._admin = admin

    def create(self, role: Role = Role.viewer) -> RegisteredUser:
        new = NewUser()
        response = self._auth.register(new.username, new.password)
        user = UserResponse.model_validate(response.raise_for_status().json())
        if role != Role.viewer:
            self._admin.change_role(user.id, role).raise_for_status()
        return RegisteredUser(new.username, new.password, user.id)
