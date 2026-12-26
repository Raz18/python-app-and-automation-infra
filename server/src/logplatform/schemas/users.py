from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from logplatform.models import Role

# Stored in lower case, so usernames are unique regardless of case.
Username = Annotated[
    str,
    StringConstraints(min_length=3, max_length=64, pattern=r"^[A-Za-z0-9._-]+$", to_lower=True),
]


class NewCredentials(BaseModel):
    # Rejecting unknown fields means a client that sends a role gets an error, not silence.
    model_config = ConfigDict(extra="forbid")

    username: Username
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: Role
    is_active: bool


class UserListResponse(BaseModel):
    users: list[UserResponse]


class ChangeRoleRequest(BaseModel):
    role: Role


class UserPath(BaseModel):
    user_id: int = Field(ge=1, le=2**31 - 1)
