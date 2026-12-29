import secrets

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

startup = {
    "name": "Monte Verde",
    "description": "Cultivos",
    "city": "Oberá",
    "category": "AgTech",
}
job = {
    "title": "Backend",
    "description": "Servicios",
    "city": "Posadas",
    "mode": "remote",
    "level": "mid",
    "technologies": ["Python"],
    "application_url": "https://example.org/apply",
}
email = "team@example.org"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    password = secrets.token_urlsafe(32)
    monkeypatch.setenv("ADMIN_PASSWORD", password)
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    with TestClient(create_app(), base_url="https://testserver/api/v1/") as c:
        c.password = password
        yield c


def authorize(c):
    response = c.post("admin/login", json={"password": c.password})
    assert response.json() == {"ok": True}
    assert all(
        flag in response.headers["set-cookie"].lower()
        for flag in ("httponly", "secure", "samesite=strict", "path=/")
    )


def submit(c, fields, kind="startup"):
    response = c.post(
        "submissions", json={"type": kind, "contact_email": email, "payload": fields}
    )
    assert response.status_code == 201
    assert response.json()["status"] == "pending"
    assert email not in response.text
    return response.json()["id"]


def test_access(client):
    c = client
    assert c.get("health").status_code == 200
    assert c.get("admin/submissions").status_code == 401
    assert c.post("admin/login", json={"password": "wrong"}).status_code == 401
    assert c.post("admin/submissions/x/approve").status_code == 401
    authorize(c)
    session = c.cookies["admin_session"]
    assert c.post("admin/logout").status_code == 200
    assert (
        c.get(
            "admin/submissions", headers={"cookie": f"admin_session={session}"}
        ).status_code
        == 401
    )


def test_approval(client):
    c = client
    sid = submit(c, startup)
    assert c.get("startups").json()["total"] == 0
    authorize(c)
    assert (
        c.get("admin/submissions?status=pending").json()["items"][0]["contact_email"]
        == email
    )
    assert c.post(f"admin/submissions/{sid}/approve").status_code == 200
    assert c.post(f"admin/submissions/{sid}/reject").status_code == 409
    company = c.get("startups?q=monTE&city=obera&category=AgTech").json()["items"][0]
    assert email not in str(company)
    jid = submit(c, dict(job, startup_id=company["id"]), "job")
    assert c.post(f"admin/submissions/{jid}/approve").status_code == 200
    assert c.get("startups/" + company["slug"]).json()["active_jobs"] == 1
    for q in ("python", "MONTE", "back"):
        found = c.get(
            f"jobs?q={q}&level=mid&mode=remote&city=Posadas&startup_id={company['id']}"
        ).json()["items"][0]
        assert c.get("jobs/" + found["id"]).json() == found
        assert email not in str(found)
    assert c.get("jobs?mode=onsite").json()["total"] == 0
    assert (
        c.get("admin/submissions?status=approved&page=2&page_size=1").json()["total"]
        == 2
    )
    assert c.get("jobs?page=0").status_code == 422


def test_rejection(client):
    sid = submit(client, startup)
    authorize(client)
    assert client.post(f"admin/submissions/{sid}/reject").status_code == 200
    assert client.get("startups").json()["total"] == 0
    assert client.get("admin/submissions?status=rejected").json()["total"] == 1
    assert client.get("jobs/missing").status_code == 404


@pytest.mark.parametrize(
    "url", ["http://example.org", "https://user:pwd@example.org", "javascript:alert(1)"]
)
def test_urls(client, url):
    assert (
        client.post(
            "submissions",
            json={
                "type": "startup",
                "contact_email": email,
                "payload": dict(startup, website=url),
            },
        ).status_code
        == 422
    )


def test_unknown_company(client):
    assert (
        client.post(
            "submissions",
            json={
                "type": "job",
                "contact_email": email,
                "payload": dict(job, startup_id="missing"),
            },
        ).status_code
        == 404
    )


def test_no_default_password(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "disabled.db"))
    with TestClient(create_app()) as c:
        assert (
            c.post("/api/v1/admin/login", json={"password": "anything"}).status_code
            == 503
        )


def test_password_rotation(client, monkeypatch):
    authorize(client)
    monkeypatch.setenv("ADMIN_PASSWORD", secrets.token_urlsafe(32))
    with TestClient(create_app(), base_url="https://testserver") as updated:
        assert (
            updated.get(
                "/api/v1/admin/submissions",
                headers={"cookie": "admin_session=" + client.cookies["admin_session"]},
            ).status_code
            == 401
        )
