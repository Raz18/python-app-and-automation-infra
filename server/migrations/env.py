from alembic import context
from sqlalchemy import create_engine

from logplatform.config import Settings
from logplatform.models import Base

# Unit tests pass their own database URL; everything else uses the app settings.
url = context.config.attributes.get("database_url") or Settings().database_url

with create_engine(url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
