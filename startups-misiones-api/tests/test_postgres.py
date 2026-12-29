"""Explicit opt-in integration test in a private PostgreSQL schema."""

import os
import uuid

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from app.main import create_app
from app.repositories import Database
from scripts.seed import seed


@pytest.mark.skipif(
    not os.environ.get("TEST_POSTGRES_URL"),
    reason="No disposable PostgreSQL configured",
)
def test_postgres(monkeypatch):
    url = os.environ["TEST_POSTGRES_URL"]
    name = "test_" + uuid.uuid4().hex
    schema = sql.Identifier(name)
    with psycopg.connect(url, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE SCHEMA {}").format(schema))
        try:
            isolated = make_conninfo(url, options="-c search_path=" + name)
            monkeypatch.setenv("DATABASE_URL", isolated)
            with TestClient(create_app()) as client:
                with Database(isolated).transaction() as repo:
                    seed(repo)
                    seed(repo)
                data = client.get("/api/v1/startups?q=stock&stage=Semilla").json()
                assert data["total"] == 1
                assert len(data["items"][0]["founders"]) == 2
                assert "contact_email" not in str(data)
        finally:
            conn.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema))
