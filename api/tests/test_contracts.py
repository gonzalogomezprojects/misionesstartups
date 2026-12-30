import pytest
from test_api import authorize, email, job, startup, submit


@pytest.mark.parametrize(
    ("path", "params", "loc", "error_type"),
    [
        ("startups", {"page": 0}, ["query", "page"], "greater_than_equal"),
        ("jobs", {"page_size": 101}, ["query", "page_size"], "less_than_equal"),
        ("jobs", {"mode": "invalid"}, ["query", "mode"], "literal_error"),
        ("jobs", {"level": "invalid"}, ["query", "level"], "literal_error"),
        (
            "admin/submissions",
            {"status": "invalid"},
            ["query", "status"],
            "literal_error",
        ),
    ],
)
def test_validation_error_shape(client, path, params, loc, error_type):
    if path.startswith("admin/"):
        authorize(client)
    response = client.get(path, params=params)
    assert response.status_code == 422
    assert response.json() == {"detail": [{"loc": loc, "type": error_type}]}


def test_submission_discriminator_error(client):
    response = client.post(
        "submissions", json={"type": "invalid", "contact_email": email, "payload": {}}
    )
    assert response.status_code == 422
    assert response.json() == {
        "detail": [{"loc": ["body"], "type": "union_tag_invalid"}]
    }


def test_directory_search_and_page_contract(client):
    authorize(client)
    zeta = submit(client, dict(startup, name="Zeta", description="Estrasse 50X_A"))
    first = submit(client, dict(startup, name="Álamo", description="Estraße 50%_A"))
    pending = submit(client, dict(startup, category="Private sector"))
    for uid in (zeta, first):
        response = client.post(f"admin/submissions/{uid}/approve")
        assert response.status_code == 200
        assert response.json() == {"id": uid, "status": "approved"}

    params = {
        "q": "  ESTRASSE  ",
        "city": "obera",
        "category": "agtech",
        "page_size": 1,
    }
    expected = {
        **startup,
        "id": first,
        "name": "Álamo",
        "description": "Estraße 50%_A",
        "slug": f"alamo-{first}",
        "founders": [],
        "active_jobs": 0,
    }
    assert client.get("startups", params=params).json() == {
        "items": [expected],
        "total": 2,
        "page": 1,
        "page_size": 1,
    }
    second_page = client.get("startups", params={**params, "page": 2}).json()
    assert [item["id"] for item in second_page["items"]] == [zeta]
    assert client.get("startups", params={**params, "page": 3}).json() == {
        "items": [],
        "total": 2,
        "page": 3,
        "page_size": 1,
    }
    assert client.get("startups", params={"q": "%_"}).json()["items"] == [expected]
    assert client.get(f"startups/alamo-{first}").json() == expected
    assert client.get("sectors").json() == [startup["category"]]

    review = client.get("admin/submissions", params={"status": "pending"})
    assert review.headers["cache-control"] == "private, no-store"
    assert review.json() == {
        "items": [
            {
                "id": pending,
                "type": "startup",
                "contact_email": email,
                "payload": {**startup, "category": "Private sector", "founders": []},
                "status": "pending",
            }
        ],
        "total": 1,
        "page": 1,
        "page_size": 20,
    }


def test_job_visibility_and_public_response(client):
    authorize(client)
    sid = submit(client, startup)
    assert client.post(f"admin/submissions/{sid}/approve").status_code == 200
    pending = submit(client, dict(job, startup_id=sid), "job")
    rejected = submit(client, dict(job, startup_id=sid), "job")
    approved = submit(client, dict(job, startup_id=sid), "job")
    assert client.post(f"admin/submissions/{rejected}/reject").status_code == 200
    for uid in (pending, rejected, approved):
        response = client.get(f"jobs/{uid}")
        assert response.status_code == 404
        assert response.json() == {"detail": "Resource not found"}
    slug = f"monte-verde-{sid}"
    assert client.get(f"startups/{slug}").json()["active_jobs"] == 0

    assert client.post(f"admin/submissions/{approved}/approve").status_code == 200
    page = client.get("jobs", params={"q": "backend monte verde python"}).json()
    published = page["items"][0]["published_at"]
    assert published
    expected = {
        **job,
        "id": approved,
        "startup_id": sid,
        "startup_name": startup["name"],
        "startup_slug": slug,
        "published_at": published,
    }
    assert page == {"items": [expected], "total": 1, "page": 1, "page_size": 20}
    assert client.get(f"jobs/{approved}").json() == expected
    assert client.get(f"startups/{slug}").json()["active_jobs"] == 1
