import secrets

import pytest
from fastapi.testclient import TestClient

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


def authorize(c):
    response = c.post("admin/login", json={"password": c.password})
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert response.headers["cache-control"] == "private, no-store"
    assert all(
        flag in response.headers["set-cookie"].lower()
        for flag in ("httponly", "secure", "samesite=strict", "path=/", "max-age=28800")
    )


def submit(c, fields, kind="startup"):
    response = c.post(
        "submissions", json={"type": kind, "contact_email": email, "payload": fields}
    )
    assert response.status_code == 201
    uid = response.json()["id"]
    assert uid and isinstance(uid, str)
    assert response.json() == {"id": uid, "status": "pending"}
    return uid


def test_access(client):
    c = client
    health = c.get("health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    denied = c.get("admin/submissions")
    assert denied.status_code == 401
    assert denied.json() == {"detail": "Login required"}
    invalid = c.post("admin/login", json={"password": "wrong"})
    assert invalid.status_code == 401
    assert invalid.json() == {"detail": "Invalid credentials"}
    assert "set-cookie" not in invalid.headers
    assert c.post("admin/submissions/x/approve").status_code == 401
    authorize(c)
    session = c.cookies["admin_session"]
    logout = c.post("admin/logout")
    assert logout.status_code == 200
    assert logout.json() == {"ok": True}
    assert "max-age=0" in logout.headers["set-cookie"].lower()
    assert "admin_session" not in c.cookies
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


def test_job_technologies_preserve_order_and_duplicates(client):
    authorize(client)
    startup_id = submit(client, startup)
    assert client.post(f"admin/submissions/{startup_id}/approve").status_code == 200
    technologies = ["TypeScript", "Python", "TypeScript", "Bash"]
    job_id = submit(
        client, dict(job, startup_id=startup_id, technologies=technologies), "job"
    )

    review = client.get("admin/submissions", params={"status": "pending"})
    assert review.status_code == 200
    [pending] = review.json()["items"]
    assert pending["id"] == job_id
    assert pending["payload"]["technologies"] == technologies

    assert client.post(f"admin/submissions/{job_id}/approve").status_code == 200
    detail = client.get(f"jobs/{job_id}")
    assert detail.status_code == 200
    assert detail.json()["technologies"] == technologies
    assert client.get("jobs", params={"q": "typescript"}).json()["items"] == [
        detail.json()
    ]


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


@pytest.mark.parametrize("company_status", ["missing", "pending", "rejected"])
def test_unknown_company(client, company_status):
    sid = "missing" if company_status == "missing" else submit(client, startup)
    if company_status == "rejected":
        authorize(client)
        assert client.post(f"admin/submissions/{sid}/reject").status_code == 200
    response = client.post(
        "submissions",
        json={
            "type": "job",
            "contact_email": email,
            "payload": dict(job, startup_id=sid),
        },
    )
    assert response.status_code == 404
    assert response.json() == {"detail": "Unknown startup"}


def test_no_default_password(sqlite_engine, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("ADMIN_PASSWORD", "")
    monkeypatch.setenv("DATABASE_PATH", str(sqlite_engine.url.database))

    from app.main import create_app

    with TestClient(create_app()) as c:
        assert (
            c.post("/api/v1/admin/login", json={"password": "anything"}).status_code
            == 503
        )


def test_password_rotation(client, monkeypatch):
    from app.main import create_app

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
