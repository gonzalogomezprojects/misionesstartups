import os
import secrets
import uuid

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from tests.db_helpers import migrated_database


@pytest.fixture
def sqlite_engine(tmp_path):
    with migrated_database(f"sqlite:///{tmp_path / 'test.db'}") as engine:
        yield engine


@pytest.fixture
def client(sqlite_engine, monkeypatch):
    password = secrets.token_urlsafe(32)
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DATABASE_PATH", str(sqlite_engine.url.database))
    monkeypatch.setenv("ADMIN_PASSWORD", password)
    monkeypatch.setenv("COOKIE_SECURE", "true")

    from app.main import create_app

    with TestClient(create_app(), base_url="https://testserver/api/v1/") as client:
        client.password = password
        yield client


@pytest.fixture
def postgres_url():
    url = os.environ.get("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("No disposable PostgreSQL configured (TEST_POSTGRES_URL)")
    name = "test_" + uuid.uuid4().hex
    schema = sql.Identifier(name)
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(schema))
        try:
            yield make_conninfo(url, options="-c search_path=" + name)
        finally:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema))


@pytest.fixture
def postgres_engine(postgres_url):
    with migrated_database(postgres_url) as engine:
        yield engine
