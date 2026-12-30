"""Migrate disposable databases without using Alembic's CLI DSN settings."""

from contextlib import contextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.db import make_engine


def alembic_config():
    return Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))


def require_empty_postgres(engine):
    if engine.dialect.name != "postgresql":
        raise RuntimeError(
            "SMOKE_POSTGRES_URL must select a disposable PostgreSQL database"
        )
    with engine.connect() as connection:
        inspector = inspect(connection)
        for schema in inspector.get_schema_names():
            if schema == "information_schema" or schema.startswith("pg_"):
                continue
            if (
                inspector.get_table_names(schema=schema)
                or inspector.get_view_names(schema=schema)
                or inspector.get_materialized_view_names(schema=schema)
                or inspector.get_sequence_names(schema=schema)
                or inspector.get_foreign_table_names(schema=schema)
            ):
                raise RuntimeError(
                    "SMOKE_POSTGRES_URL must select an empty PostgreSQL database"
                )


@contextmanager
def migrated_database(url, *, smoke_postgres=False):
    engine = make_engine(url)
    try:
        if smoke_postgres:
            require_empty_postgres(engine)
        with engine.connect() as connection:
            config = alembic_config()
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
            connection.commit()
        yield engine
    finally:
        engine.dispose()
