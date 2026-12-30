"""Search and pagination contracts across dialects, with PostgreSQL SQL budgets."""

import re
import secrets
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from test_api import authorize

from app.models import (
    Founder,
    Job,
    JobTechnology,
    Startup,
    StartupFounder,
    StartupFounderRequest,
    Submission,
)

STAMP = datetime(2025, 1, 2, tzinfo=UTC)
EARLIER = STAMP - timedelta(days=1)
CONTACT_EMAIL = "private@example.org"


@pytest.fixture
def postgres_client(postgres_engine, postgres_url, monkeypatch):
    from app.main import create_app

    password = secrets.token_urlsafe(32)
    monkeypatch.setenv("DATABASE_URL", postgres_url)
    monkeypatch.setenv("ADMIN_PASSWORD", password)
    monkeypatch.setenv("COOKIE_SECURE", "true")
    with TestClient(create_app(), base_url="https://testserver/api/v1/") as client:
        client.password = password
        yield client


@pytest.fixture(params=["client", "postgres_client"], ids=["sqlite", "postgres"])
def directory_client(request):
    return request.getfixturevalue(request.param)


def startup(session, uid, *, status="approved", created_at=STAMP, **fields):
    values = {
        "slug": f"Slug-{uid}",
        "name": uid,
        "category": "Software",
        "city": "Oberá",
        "description": "Cultivos",
    }
    values.update(fields)
    company = Startup(id=uid, **values)
    session.add(
        Submission(
            id=uid,
            startup=company,
            contact_email=CONTACT_EMAIL,
            status=status,
            created_at=created_at,
            published_at=STAMP if status == "approved" else None,
        )
    )
    return company


def job(
    session,
    uid,
    company,
    *,
    status="approved",
    created_at=STAMP,
    published_at=STAMP,
    technologies=("Python",),
    **fields,
):
    values = {
        "title": "Backend",
        "description": "Servicios",
        "city": "Oberá",
        "mode": "remote",
        "level": "mid",
        "application_url": "https://example.org/apply",
    }
    values.update(fields)
    listing = Job(id=uid, startup=company, **values)
    # Deliberately insert out of position order; duplicate names are preserved.
    listing.technologies = [
        JobTechnology(position=position, name=name)
        for position, name in reversed(list(enumerate(technologies)))
    ]
    session.add(
        Submission(
            id=uid,
            job=listing,
            contact_email=CONTACT_EMAIL,
            status=status,
            created_at=created_at,
            published_at=published_at if status == "approved" else None,
        )
    )
    return listing


def get(client, path, **params):
    return client.get(path, params=params).raise_for_status().json()


def ids(page):
    return [item["id"] for item in page["items"]]


def assert_public(item):
    assert not {"contact_email", "status", "created_at", "payload"}.intersection(item)
    assert not any(key.endswith("_folded") for key in item)
    assert CONTACT_EMAIL not in str(item)
    assert all("authorized" not in founder for founder in item.get("founders", []))


def test_unicode_filters_are_folded_but_exact(directory_client):
    client = directory_client
    with client.app.state.session_factory.begin() as session:
        fields = {
            "category": "Straße Tech",
            "city": "Oberá Norte",
            "stage": "Expansión",
        }
        company = startup(session, "Straße-Á", **fields)
        for field, value in (
            ("category", "Straße  Tech"),
            ("city", "Oberá Norte Chico"),
            ("stage", "Pre Expansión"),
        ):
            startup(session, field, **dict(fields, **{field: value}))
        job(session, "target-job", company, city="Oberá Norte")
        job(session, "other-city", company, city="Oberá  Norte")
        other = startup(session, "Straße-Á-more")
        job(session, "other-company", other, city="Oberá Norte")

    exact = {
        "category": "STRASSE TECH",
        "city": "OBERA\u0301 NORTE",
        "stage": "expansion",
    }
    assert ids(get(client, "startups", **exact)) == ["Straße-Á"]
    for field, value in (
        ("category", "strasse"),
        ("category", " strasse tech "),
        ("city", "obera"),
        ("stage", "expansio"),
    ):
        assert get(client, "startups", **dict(exact, **{field: value}))["total"] == 0

    exact_job = {"city": "OBERA\u0301 NORTE", "startup_id": "STRASSE-A\u0301"}
    assert ids(get(client, "jobs", **exact_job)) == ["target-job"]
    for field, value in (("city", "obera"), ("startup_id", " strasse-a")):
        assert get(client, "jobs", **dict(exact_job, **{field: value}))["total"] == 0


def test_q_is_literal_and_job_search_crosses_ordered_fields(directory_client):
    client = directory_client
    literal = r"Módulo%_\X"
    with client.app.state.session_factory.begin() as session:
        company = startup(session, "target", name="Café Straße", problem=literal)
        decoy = startup(session, "decoy", name="Café Straße", problem="MóduloabX")
        tech = ["Zéta", literal, "Ómega", "Zéta"]
        job(session, "target-job", company, title="Diseño", technologies=tech)
        job(
            session,
            "decoy-job",
            decoy,
            title="Diseño",
            technologies=["Zéta", "MóduloabX", "Ómega", "Zéta"],
        )

    for path, target in (("startups", "target"), ("jobs", "target-job")):
        for term in ("%", "_", "\\", r"  MODULO%_\x  "):
            found = get(client, path, q=term)
            assert (ids(found), found["total"]) == ([target], 1)

    [item] = get(client, "jobs", q=r"NO CAFE STRASSE ZETA MODULO%_\x OMEGA ZETA")[
        "items"
    ]
    assert item["id"] == "target-job"
    assert item["technologies"] == tech
    assert get(client, "jobs", q="diseño zeta")["total"] == 0
    assert get(client, "jobs", q=r"omega modulo%_\x")["total"] == 0
    assert get(client, "jobs", q="servicios")["total"] == 0


def test_sectors_are_distinct_and_sorted_without_folding(directory_client):
    client = directory_client
    with client.app.state.session_factory.begin() as session:
        for i, category in enumerate(("Ágtech", "Agtech", "agtech", "Agtech")):
            startup(session, f"sector-{i}", category=category)
        startup(session, "not-public", status="pending", category="Privado")
    assert get(client, "sectors") == ["Agtech", "agtech", "Ágtech"]


def test_search_fields_follow_orm_updates(directory_client):
    client = directory_client
    with client.app.state.session_factory.begin() as session:
        company = startup(session, "editable", name="Vieja", stage="Idea")
        job(session, "editable-job", company, technologies=["Java"])
    with client.app.state.session_factory.begin() as session:
        company = session.get(Startup, "editable")
        company.name = "Nómbre Straße"
        company.stage = "Expansión"
        session.get(JobTechnology, ("editable-job", 0)).name = "Pythón"
    assert ids(get(client, "startups", q="nombre strasse", stage="expansion")) == [
        "editable"
    ]
    assert ids(get(client, "jobs", q="nombre strasse python")) == ["editable-job"]
    assert get(client, "jobs", q="vieja java")["total"] == 0


def test_stable_pages_keep_filtered_total_past_the_end(directory_client):
    client = directory_client
    with client.app.state.session_factory.begin() as session:
        b = startup(session, "startup-b", name="Straße", category="Coincide")
        a = startup(session, "startup-a", name="STRASSE", category="Coincide")
        startup(
            session,
            "startup-0-older",
            name="Strásse",
            category="Coincide",
            created_at=EARLIER,
        )
        startup(session, "other", name="Antes")
        job(session, "job-b", b, city="Coincide")
        job(session, "job-a", a, city="Coincide")
        job(session, "job-0-older", a, city="Coincide", created_at=EARLIER)
        job(session, "job-0-old-publication", a, city="Coincide", published_at=EARLIER)
        job(session, "job-other", a)
        startup(session, "pending-b", status="pending")
        startup(session, "pending-a", status="pending")
        startup(session, "pending-0-older", status="pending", created_at=EARLIER)

    authorize(client)
    for path, filters, expected in (
        (
            "startups",
            {"category": "coincide"},
            ["startup-a", "startup-b", "startup-0-older"],
        ),
        (
            "jobs",
            {"city": "coincide"},
            ["job-a", "job-b", "job-0-older", "job-0-old-publication"],
        ),
        (
            "admin/submissions",
            {"status": "pending"},
            ["pending-a", "pending-b", "pending-0-older"],
        ),
    ):
        for page, uid in enumerate(expected, start=1):
            data = get(client, path, page=page, page_size=1, **filters)
            assert (ids(data), data["total"]) == ([uid], len(expected))
        page = len(expected) + 1
        assert get(client, path, page=page, page_size=1, **filters) == {
            "page": page,
            "page_size": 1,
            "items": [],
            "total": len(expected),
        }


def test_details_use_exact_public_keys(directory_client):
    client = directory_client
    with client.app.state.session_factory.begin() as session:
        company = startup(session, "company", slug="Café-Straße")
        company.founder_links.append(
            StartupFounder(
                founder=Founder(id="founder", full_name="Ada Demo"), role="CEO"
            )
        )
        pending = startup(session, "pending", status="pending")
        startup(session, "rejected", status="rejected")
        job(session, "Job-Éß", company)
        job(session, "pending-job", company, status="pending")
        job(session, "rejected-job", company, status="rejected")
        job(session, "hidden-company-job", pending)

    starts = get(client, "startups")
    jobs = get(client, "jobs")
    assert (ids(starts), starts["total"]) == (["company"], 1)
    assert (ids(jobs), jobs["total"]) == (["Job-Éß"], 1)
    for path, key, index, missing in (
        (
            "startups",
            "Café-Straße",
            starts,
            (
                "café-Straße",
                "Cafe\u0301-Straße",
                "cafe-strasse",
                "company",
                "Slug-pending",
                "Slug-rejected",
            ),
        ),
        (
            "jobs",
            "Job-Éß",
            jobs,
            (
                "job-Éß",
                "Job-E\u0301ß",
                "job-ess",
                "pending-job",
                "rejected-job",
                "hidden-company-job",
            ),
        ),
    ):
        item = get(client, f"{path}/{key}")
        assert item == index["items"][0]
        assert_public(item)
        for other in missing:
            assert client.get(f"{path}/{other}").status_code == 404
    assert starts["items"][0]["active_jobs"] == 1
    assert starts["items"][0]["founders"] == [
        {"id": "founder", "full_name": "Ada Demo", "role": "CEO"}
    ]


@contextmanager
def capture_selects(engine):
    selects = []

    def before(_conn, _cursor, statement, _params, context, _many):
        sql = " ".join(statement.lower().split())
        if sql.startswith(("select ", "with ")):
            selects.append([sql, None])
            context._captured_select = selects[-1]

    def after(_conn, cursor, _statement, _params, context, _many):
        captured = getattr(context, "_captured_select", None)
        if captured is not None:
            captured[1] = cursor.rowcount

    event.listen(engine, "before_cursor_execute", before)
    event.listen(engine, "after_cursor_execute", after)
    try:
        yield selects
    finally:
        event.remove(engine, "before_cursor_execute", before)
        event.remove(engine, "after_cursor_execute", after)


@pytest.fixture
def populated_postgres(postgres_client):
    with postgres_client.app.state.session_factory.begin() as session:
        for i in range(8):
            created_at = STAMP - timedelta(seconds=i)
            company = startup(session, f"s{i}", created_at=created_at)
            company.founder_links.append(
                StartupFounder(
                    founder=Founder(id=f"f{i}", full_name=f"Founder {i}"), role="CEO"
                )
            )
            company.founder_requests.append(
                StartupFounderRequest(
                    position=0, full_name=f"Founder {i}", role="CEO", authorized=True
                )
            )
            job(session, f"j{i}", company, created_at=created_at)
    authorize(postgres_client)
    return postgres_client


@pytest.mark.parametrize(
    "path, budget, total",
    [("startups", 3, 8), ("jobs", 3, 8), ("admin/submissions", 4, 16)],
)
def test_postgres_select_count_stays_fixed_as_pages_grow(
    populated_postgres, path, budget, total
):
    client = populated_postgres
    engine = client.app.state.session_factory.kw["bind"]
    counts = []
    for size in (2, 6):
        # Both admin pages contain startups and jobs, so both loaders are exercised.
        with capture_selects(engine) as captured:
            data = get(client, path, page_size=size)
        assert (len(data["items"]), data["total"]) == (size, total)
        # Admin's cookie lookup is independent of the directory/review query plan.
        selects = [
            (sql, rows)
            for sql, rows in captured
            if not re.search(r"\bfrom sessions\b", sql)
        ]
        assert 0 < len(selects) <= budget, selects
        counts.append(len(selects))
        # With one of each child per parent, no SELECT should return more than the
        # requested page. This catches unbounded eager loads even without N+1s.
        assert all(0 <= rows <= size for _, rows in selects), selects
    assert counts[0] == counts[1], counts


@pytest.mark.parametrize("path", ["startups/Slug-s3", "jobs/j3"])
def test_postgres_detail_loads_only_requested_rows(populated_postgres, path):
    client = populated_postgres
    engine = client.app.state.session_factory.kw["bind"]
    with capture_selects(engine) as selects:
        item = get(client, path)
    assert item["id"] == ("s3" if path.startswith("startups/") else "j3")
    assert 0 < len(selects) <= 2, selects
    assert all(0 <= rows <= 1 for _, rows in selects), selects
