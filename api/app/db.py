"""Build the persistence engine and ORM session factory without creating tables."""

from pathlib import Path
from sqlite3 import Connection as SQLiteConnection

from psycopg import ProgrammingError
from psycopg.conninfo import conninfo_to_dict
from sqlalchemy import create_engine, event
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import Session, sessionmaker

_SQLITE_PREFIX = "sqlite:///"


def make_engine(url: str) -> Engine:
    if url.startswith(_SQLITE_PREFIX):
        path = url.removeprefix(_SQLITE_PREFIX)
        if not path:
            raise ValueError("SQLite requires a database path.")
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        engine = create_engine(
            URL.create("sqlite", database=path),
            connect_args={"check_same_thread": False, "timeout": 15},
            hide_parameters=True,
        )

        @event.listens_for(engine, "connect")
        def configure_connection(connection: SQLiteConnection, _record) -> None:
            connection.isolation_level = None
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys = ON")
            finally:
                cursor.close()

        @event.listens_for(engine, "begin")
        def begin_sqlite(connection) -> None:
            # SQLite has no row-level FOR UPDATE; keep its test transactions serialized.
            connection.exec_driver_sql("BEGIN IMMEDIATE")

        return engine

    if not url.strip():
        raise ValueError("A PostgreSQL DSN is required.")
    try:
        options = conninfo_to_dict(url)
    except ProgrammingError:
        raise ValueError("Invalid PostgreSQL DSN.") from None
    return create_engine(
        "postgresql+psycopg://", connect_args=options, hide_parameters=True
    )


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)
