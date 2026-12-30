from test_api import authorize, startup, submit

from app.db import make_session_factory
from scripts.seed import seed


def test_directory(client):
    authorize(client)
    person = {"full_name": "Ada Demo", "role": "CEO", "authorized": True}
    fields = dict(
        startup,
        stage="Semilla",
        problem="Sequía",
        founders=[person, dict(person, full_name="Beto Demo", role="CTO")],
    )
    uid = submit(client, fields)
    response = client.get("admin/submissions", params={"status": "pending"})
    assert response.status_code == 200
    [pending] = response.json()["items"]
    assert pending["id"] == uid
    assert pending["payload"]["founders"] == fields["founders"]

    assert client.post(f"admin/submissions/{uid}/approve").status_code == 200
    for term in ["sequia", "cultivos", "monte"]:
        item = client.get("startups", params={"stage": "semilla", "q": term}).json()[
            "items"
        ][0]
        assert len(item["founders"]) == 2
        assert "authorized" not in str(item)
    assert client.get("startups?stage=Idea").json()["total"] == 0
    assert client.get("sectors").json() == ["AgTech"]
    assert client.get("startups/" + item["slug"]).json() == item
    fields["founders"][0]["authorized"] = False
    assert (
        client.post(
            "submissions",
            json={
                "type": "startup",
                "payload": fields,
                "contact_email": "demo@example.org",
            },
        ).status_code
        == 422
    )


def test_seed(sqlite_engine, client):
    sessions = make_session_factory(sqlite_engine)
    snapshots = []
    for _ in range(2):
        with sessions.begin() as session:
            seed(session)
        snapshots.append(
            (
                client.get("startups").raise_for_status().json(),
                client.get("jobs").raise_for_status().json(),
            )
        )

    first, second = snapshots
    assert first == second
    startups, jobs = second
    assert startups["total"] == jobs["total"] == 6
    companies = {item["name"]: item for item in startups["items"]}
    assert set(companies) == {
        "Selva Digital",
        "Yerba Data",
        "Paraná Salud",
        "Guaraní Urban",
        "Ruta Verde",
        "Iguazú Cloud",
    }
    assert sorted(item["startup_id"] for item in jobs["items"]) == sorted(
        item["id"] for item in companies.values()
    )
    assert all(item["title"] == "Desarrollador/a Full Stack" for item in jobs["items"])
    selva = {
        founder["full_name"]: founder
        for founder in companies["Selva Digital"]["founders"]
    }
    assert set(selva) == {"Luz Demo", "Nicolás Demo"}
    [yerba] = companies["Yerba Data"]["founders"]
    shared = selva["Nicolás Demo"]
    assert shared["id"] == yerba["id"]
    assert (shared["role"], yerba["role"]) == ("CTO", "CEO")
