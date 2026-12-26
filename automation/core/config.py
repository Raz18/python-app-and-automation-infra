from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AUTOMATION_")

    base_url: str = "http://localhost:8080"
    timeout_seconds: float = 10
    # The Admin that the Compose stack creates at first start.
    admin_username: str = "admin"
    admin_password: str = "admin-password"
    max_failed_logins: int = 5
