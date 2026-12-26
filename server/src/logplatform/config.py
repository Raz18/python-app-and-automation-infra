"""Application settings, read from environment variables.

Every setting has the prefix ``LOGPLATFORM_`` in the environment, so
``LOGPLATFORM_DATABASE_URL`` fills ``database_url``. Nothing else in the
code base reads ``os.environ`` directly.
"""

from datetime import timedelta

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LOGPLATFORM_")

    environment: str = "development"
    database_url: str = "postgresql+psycopg://logplatform:logplatform@localhost:5432/logplatform"

    # The first Admin. The password has no default, so a deployment must choose one.
    admin_username: str = "admin"
    admin_password: SecretStr | None = None

    access_token_lifetime: timedelta = timedelta(minutes=15)
    refresh_token_lifetime: timedelta = timedelta(days=7)
    max_failed_logins: int = 5
    lockout_duration: timedelta = timedelta(minutes=1)
    # Browsers send Secure cookies over HTTPS only; turn off for plain HTTP stacks.
    cookie_secure: bool = True
