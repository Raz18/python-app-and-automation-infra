from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from flask.testing import FlaskClient
from pydantic import SecretStr

from logplatform import create_app
from logplatform.config import Settings

SERVER_DIR = Path(__file__).parents[1]


@pytest.fixture
def alembic_config(tmp_path: Path) -> Config:
    config = Config(toml_file=SERVER_DIR / "pyproject.toml")
    config.attributes["database_url"] = f"sqlite:///{tmp_path / 'test.sqlite'}"
    command.upgrade(config, "head")
    return config


@pytest.fixture
def settings(alembic_config: Config) -> Settings:
    return Settings(
        database_url=alembic_config.attributes["database_url"],
        admin_password=SecretStr("admin-password"),
    )


@pytest.fixture
def client(settings: Settings) -> FlaskClient:
    return create_app(settings).test_client()
