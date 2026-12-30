from test_api import authorize, startup, submit


def test_founder_consent_is_required_and_only_visible_to_moderators(client):
    authorize(client)
    person = {"full_name": "Ada Demo", "role": "CEO", "authorized": True}
    fields = dict(
        startup,
        founders=[person, dict(person, full_name="Beto Demo", role="CTO")],
    )
    uid = submit(client, fields)
    review = client.get("admin/submissions", params={"status": "pending"})
    [pending] = review.raise_for_status().json()["items"]
    assert pending["id"] == uid
    assert pending["payload"]["founders"] == fields["founders"]

    assert client.post(f"admin/submissions/{uid}/approve").status_code == 200
    [company] = client.get("startups").raise_for_status().json()["items"]
    assert company["id"] == uid
    assert {
        founder["full_name"]: founder["role"] for founder in company["founders"]
    } == {
        "Ada Demo": "CEO",
        "Beto Demo": "CTO",
    }
    assert all("authorized" not in founder for founder in company["founders"])

    invalid = client.post(
        "submissions",
        json={
            "type": "startup",
            "payload": dict(fields, founders=[dict(person, authorized=False)]),
            "contact_email": "demo@example.org",
        },
    )
    assert invalid.status_code == 422
