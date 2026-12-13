from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AUTOMATION_")

    base_url: str = "http://localhost:8080"
    timeout_seconds: float = 10
