"""Application settings, read from environment variables.

Every setting has the prefix ``LOGPLATFORM_`` in the environment, so
``LOGPLATFORM_DATABASE_URL`` fills ``database_url``. Nothing else in the
code base reads ``os.environ`` directly.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LOGPLATFORM_")

    environment: str = "development"
    database_url: str = "postgresql+psycopg://logplatform:logplatform@localhost:5432/logplatform"
