"""Explicit opt-in integration test in a private PostgreSQL schema."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.orm import Session
from test_api import authorize, startup, submit

from app.db import make_session_factory
from app.models import Founder, Startup, StartupFounder, Submission
from scripts.seed import seed

PASSWORD = "postgres-test-password"
BASE_URL = "https://testserver/api/v1/"


@pytest.fixture
def postgres_app(postgres_engine, postgres_url, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    monkeypatch.setenv("ADMIN_PASSWORD", PASSWORD)
    monkeypatch.setenv("COOKIE_SECURE", "true")

    from app.main import create_app

    return create_app()


def test_postgres(postgres_app, postgres_engine):
    sessions = make_session_factory(postgres_engine)
    for _ in range(2):
        with sessions.begin() as session:
            seed(session)
    with TestClient(postgres_app, base_url=BASE_URL) as client:
        assert client.get("startups").raise_for_status().json()["total"] == 6
        assert client.get("jobs").raise_for_status().json()["total"] == 6
        data = client.get("startups?q=stock&stage=Semilla").raise_for_status().json()
        assert data["total"] == 1
        assert len(data["items"][0]["founders"]) == 2
        assert "contact_email" not in str(data)


@pytest.mark.parametrize("field", ["name", "description", "problem"])
def test_submission_rejects_text_with_nul(postgres_app, postgres_engine, field):
    with TestClient(postgres_app, base_url=BASE_URL) as client:
        response = client.post(
            "submissions",
            json={
                "type": "startup",
                "contact_email": "demo@example.org",
                "payload": {**startup, field: "texto\x00inválido"},
            },
        )
    assert response.status_code == 422
    assert response.json() == {
        "detail": [
            {"loc": ["body", "startup", "payload", field], "type": "value_error"}
        ]
    }
    with postgres_engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(Submission)) == 0


def test_concurrent_approval(postgres_app):
    with TestClient(postgres_app, base_url=BASE_URL) as client:
        client.password = PASSWORD
        authorize(client)
        uid = submit(
            client,
            dict(
                startup,
                founders=[{"full_name": "Ada Demo", "role": "CEO", "authorized": True}],
            ),
        )
        ready = Barrier(2, timeout=5)

        def approve():
            ready.wait()
            return client.post(f"admin/submissions/{uid}/approve")

        with ThreadPoolExecutor(max_workers=2) as pool:
            requests = [pool.submit(approve) for _ in range(2)]
            success, conflict = sorted(
                [request.result(timeout=10) for request in requests],
                key=lambda response: response.status_code,
            )

        assert success.status_code == 200
        assert success.json() == {"id": uid, "status": "approved"}
        assert conflict.status_code == 409
        assert conflict.json() == {"detail": "Already reviewed"}
        founders = client.get(f"startups/monte-verde-{uid}").json()["founders"]
        assert len(founders) == 1
        assert founders[0]["full_name"] == "Ada Demo"
        assert founders[0]["role"] == "CEO"
        assert "authorized" not in founders[0]


def test_failed_approval_commit_is_atomic(postgres_app, postgres_engine):
    with TestClient(
        postgres_app, base_url=BASE_URL, raise_server_exceptions=False
    ) as client:
        client.password = PASSWORD
        authorize(client)
        uid = submit(
            client,
            dict(
                startup,
                founders=[{"full_name": "Ada Demo", "role": "CEO", "authorized": True}],
            ),
        )
        slug = f"monte-verde-{uid}"
        flushed = []

        def fail_commit(session):
            session.flush()
            publication = session.execute(
                select(Submission.status, Submission.published_at, Startup.slug)
                .join(Startup, Startup.id == Submission.startup_id)
                .where(Submission.id == uid)
            ).one()
            founder_id = session.scalars(
                select(StartupFounder.founder_id).where(
                    StartupFounder.startup_id == uid
                )
            ).one()
            flushed.append((publication, founder_id))
            raise RuntimeError("simulated failure before commit")

        event.listen(Session, "before_commit", fail_commit)
        try:
            response = client.post(f"admin/submissions/{uid}/approve")
        finally:
            event.remove(Session, "before_commit", fail_commit)

        assert response.status_code == 500
        [((status, published_at, saved_slug), founder_id)] = flushed
        assert (status, saved_slug) == ("approved", slug)
        assert published_at is not None

        sessions = make_session_factory(postgres_engine)
        with sessions() as session:
            submission = session.get(Submission, uid)
            assert submission.status == "pending"
            assert submission.published_at is None
            assert submission.startup.slug is None
            assert submission.startup.founder_links == []
            assert session.get(Founder, founder_id) is None
        assert client.get(f"startups/{slug}").status_code == 404
        assert client.post(f"admin/submissions/{uid}/approve").status_code == 200
        [founder] = client.get(f"startups/{slug}").raise_for_status().json()["founders"]
        assert founder["full_name"] == "Ada Demo"
