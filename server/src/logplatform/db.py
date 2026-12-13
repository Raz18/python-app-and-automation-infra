"""Database engine and session factory.

The engine is created once per application and stored on the app, not in
a module-level global, so each test can build an app with its own database.
"""

from flask import Flask, current_app
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

_EXTENSION_KEY = "logplatform_db"


def init_db(app: Flask, database_url: str) -> None:
    # pool_pre_ping checks a pooled connection is alive before handing it out,
    # so a database restart does not surface as a failed request.
    engine = create_engine(database_url, pool_pre_ping=True)
    app.extensions[_EXTENSION_KEY] = sessionmaker(bind=engine, expire_on_commit=False)


def session_factory() -> sessionmaker[Session]:
    factory: sessionmaker[Session] = current_app.extensions[_EXTENSION_KEY]
    return factory


def engine() -> Engine:
    bind = session_factory().kw["bind"]
    assert isinstance(bind, Engine)
    return bind


def database_is_reachable() -> bool:
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
