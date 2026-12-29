from test_api import authorize, client, startup, submit  # noqa: F401


def test_directory(client):  # noqa: F811
    authorize(client)
    person = {"full_name": "Ada Demo", "role": "CEO", "authorized": True}
    fields = dict(
        startup,
        stage="Semilla",
        problem="Sequía",
        founders=[person, dict(person, full_name="Beto Demo", role="CTO")],
    )
    uid = submit(client, fields)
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


def test_seed(tmp_path):
    from app.repositories import Database
    from scripts.seed import seed

    db = Database("sqlite:///" + str(tmp_path / "test.db"))
    db.initialize()
    with db.transaction() as repo:
        seed(repo)
        seed(repo)
        assert len(repo.rows("startup")) == 6
        assert len(repo.rows("job")) == 6
        assert (
            repo.teams()["demo-company-0"][1]["id"]
            == repo.teams()["demo-company-1"][0]["id"]
        )
