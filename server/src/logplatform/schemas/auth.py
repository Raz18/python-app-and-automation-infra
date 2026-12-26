from pydantic import BaseModel, Field

from logplatform.schemas.users import Username


class LoginRequest(BaseModel):
    username: Username
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str | None = Field(
        default=None, description="Leave out to use the refresh token cookie."
    )


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int = Field(description="Seconds until the access token expires.")
