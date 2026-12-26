"""Create the first Admin: ``python -m logplatform.seed``. Safe to run at every start."""

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from logplatform.config import Settings
from logplatform.models import Role, User
from logplatform.passwords import hash_password
from logplatform.schemas.users import NewCredentials


def seed_admin(db: Session, settings: Settings) -> None:
    if db.scalar(select(User.id).where(User.role == Role.ADMIN).limit(1)):
        return
    if settings.admin_password is None:
        raise SystemExit("Set LOGPLATFORM_ADMIN_PASSWORD to create the first Admin.")
    admin = NewCredentials(
        username=settings.admin_username,
        password=settings.admin_password.get_secret_value(),
    )
    db.add(
        User(
            username=admin.username,
            password_hash=hash_password(admin.password),
            role=Role.ADMIN,
        )
    )


if __name__ == "__main__":
    settings = Settings()
    with Session(create_engine(settings.database_url)) as db, db.begin():
        seed_admin(db, settings)
