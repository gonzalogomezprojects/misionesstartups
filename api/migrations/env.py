"""Run online migrations using a PostgreSQL DSN or an explicit connection."""

from alembic import context
from sqlalchemy.engine import Connection

from app.config import MigrationSettings
from app.db import make_engine
from app.models import Base


def migrate(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations() -> None:
    if context.is_offline_mode():
        raise SystemExit("Run Alembic online against a PostgreSQL database.")

    connection = context.config.attributes.get("connection")
    if connection is not None:
        migrate(connection)
        return

    dsn = MigrationSettings().database_url.get_secret_value()
    if not dsn.strip():
        raise SystemExit("Set MIGRATION_DATABASE_URL to a PostgreSQL database.")
    if dsn.startswith("sqlite:///"):
        raise SystemExit("MIGRATION_DATABASE_URL must be a PostgreSQL DSN.")
    try:
        engine = make_engine(dsn)
    except ValueError:
        raise SystemExit("MIGRATION_DATABASE_URL must be a PostgreSQL DSN.") from None
    try:
        with engine.connect() as connection:
            migrate(connection)
    finally:
        engine.dispose()


run_migrations()
