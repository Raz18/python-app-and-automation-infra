import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from logplatform.config import Settings
from logplatform.models import Role, User
from logplatform.seed import seed_admin


def test_migrations_match_the_models(alembic_config: Config) -> None:
    command.check(alembic_config)


def test_seeding_twice_creates_one_admin(settings: Settings) -> None:
    with Session(create_engine(settings.database_url)) as db:
        seed_admin(db, settings)
        seed_admin(db, settings)

        admin = db.scalars(select(User)).one()
        assert admin.username == "admin"
        assert admin.role == Role.ADMIN


def test_seeding_without_a_password_stops_the_start(settings: Settings) -> None:
    settings.admin_password = None
    with (
        Session(create_engine(settings.database_url)) as db,
        pytest.raises(SystemExit, match="LOGPLATFORM_ADMIN_PASSWORD"),
    ):
        seed_admin(db, settings)
