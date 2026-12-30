from datetime import UTC, datetime

import pytest
from alembic import command
from psycopg.conninfo import conninfo_to_dict
from pydantic import ValidationError
from sqlalchemy import MetaData, Table, create_engine, delete, insert, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import (
    AdminSession,
    Founder,
    Job,
    JobTechnology,
    Startup,
    StartupFounder,
    StartupFounderRequest,
    Submission,
)
from tests.db_helpers import alembic_config as make_alembic_config
from tests.db_helpers import migrated_database


@pytest.fixture
def alembic_config():
    return make_alembic_config()


@pytest.fixture
def migration_database(postgres_url, monkeypatch):
    monkeypatch.setenv("MIGRATION_DATABASE_URL", postgres_url)
    engine = create_engine(
        "postgresql+psycopg://", connect_args=conninfo_to_dict(postgres_url)
    )
    try:
        yield engine
    finally:
        engine.dispose()


def test_migration_requires_explicit_database(alembic_config, monkeypatch):
    monkeypatch.delenv("MIGRATION_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "postgresql://localhost/legacy")
    with pytest.raises(ValidationError, match="MIGRATION_DATABASE_URL"):
        command.upgrade(alembic_config, "head")


def test_sqlite_migration_uses_explicit_connection(tmp_path, monkeypatch):
    monkeypatch.setenv("MIGRATION_DATABASE_URL", "not a valid PostgreSQL DSN")
    path = tmp_path / "migrated.db"
    with migrated_database(f"sqlite:///{path}") as engine:
        # A fresh connection must see the committed migration and enforce FKs.
        engine.dispose()
        with engine.connect() as connection:
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
            assert connection.exec_driver_sql(
                "SELECT version_num FROM alembic_version"
            ).scalar_one()
            assert {"startups", "jobs", "submissions"} <= set(
                inspect(connection).get_table_names()
            )


def test_migration_round_trip(alembic_config, migration_database):
    tables = {
        "alembic_version",
        "founders",
        "job_technologies",
        "jobs",
        "sessions",
        "startup_founder_requests",
        "startup_founders",
        "startups",
        "submissions",
    }
    command.upgrade(alembic_config, "head")
    assert set(inspect(migration_database).get_table_names()) == tables
    command.check(alembic_config)
    command.downgrade(alembic_config, "base")
    assert inspect(migration_database).get_table_names() == ["alembic_version"]
    command.upgrade(alembic_config, "head")
    assert set(inspect(migration_database).get_table_names()) == tables


def test_upgrade_from_0001_backfills_without_losing_data(
    alembic_config, migration_database
):
    command.upgrade(alembic_config, "0001")
    now = datetime(2025, 1, 2, tzinfo=UTC)
    company_id, job_id = "Straße-Á", "legacy-job"
    # Reflect revision 0001, not the current ORM: these inserts must also run
    # when the folded columns do not exist yet.
    rows = {
        "startups": [
            {
                "id": company_id,
                "slug": "legacy-slug",
                "name": "Café Straße",
                "category": "Straße Tech",
                "city": "Obera\u0301 Norte",
                "stage": "Expansión",
                "description": "Solución Útil",
                "problem": "Falta de Agua",
            }
        ],
        "jobs": [
            {
                "id": job_id,
                "startup_id": company_id,
                "title": "Diseño Straße",
                "city": "Iguazú Norte",
                "description": "Servicios históricos",
                "mode": "remote",
                "level": "mid",
                "application_url": "https://example.org/apply",
            }
        ],
        "job_technologies": [
            {"job_id": job_id, "position": 1, "name": "Straße"},
            {"job_id": job_id, "position": 0, "name": "Pytho\u0301n"},
        ],
        "founders": [{"id": "legacy-founder", "full_name": "José Demo"}],
        "startup_founders": [
            {"startup_id": company_id, "founder_id": "legacy-founder", "role": "CEO"}
        ],
        "startup_founder_requests": [
            {
                "startup_id": company_id,
                "position": 0,
                "full_name": "José Demo",
                "role": "CEO",
                "authorized": True,
            }
        ],
        "submissions": [
            {
                "id": uid,
                "startup_id": sid,
                "job_id": jid,
                "contact_email": "legacy@example.org",
                "status": "approved",
                "created_at": now,
                "published_at": now,
            }
            for uid, sid, jid in (
                (company_id, company_id, None),
                (job_id, None, job_id),
            )
        ],
        "sessions": [{"digest": "b" * 64, "expires_at": now}],
    }
    with migration_database.begin() as conn:
        assert (
            conn.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()
            == "0001"
        )
        metadata = MetaData()
        tables = {name: Table(name, metadata, autoload_with=conn) for name in rows}
        snapshots = {}
        for name, values in rows.items():
            table = tables[name]
            conn.execute(table.insert(), values)
            query = select(*table.c).order_by(*table.primary_key.columns)
            snapshots[name] = (query, conn.execute(query).all())

    command.upgrade(alembic_config, "head")

    with migration_database.connect() as conn:
        for name, (query, expected) in snapshots.items():
            assert conn.execute(query).all() == expected, name
        assert conn.exec_driver_sql(
            "SELECT id_folded, name_folded, category_folded, city_folded, "
            "stage_folded, search_folded FROM startups"
        ).one() == (
            "strasse-a",
            "cafe strasse",
            "strasse tech",
            "obera norte",
            "expansion",
            "cafe strasse solucion util falta de agua",
        )
        assert conn.exec_driver_sql(
            "SELECT title_folded, city_folded FROM jobs"
        ).one() == (
            "diseno strasse",
            "iguazu norte",
        )
        assert conn.exec_driver_sql(
            "SELECT position, name_folded FROM job_technologies ORDER BY position"
        ).all() == [(0, "python"), (1, "strasse")]


def test_migration_leaves_existing_schema_untouched(alembic_config, migration_database):
    with migration_database.begin() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE submissions (id text PRIMARY KEY, payload text)"
        )
        conn.exec_driver_sql("INSERT INTO submissions VALUES ('existing', '{}')")

    with pytest.raises(RuntimeError, match="requires an empty PostgreSQL schema"):
        command.upgrade(alembic_config, "head")

    assert inspect(migration_database).get_table_names() == ["submissions"]
    with migration_database.connect() as conn:
        assert conn.exec_driver_sql("SELECT * FROM submissions").one() == (
            "existing",
            "{}",
        )


def test_relational_models_and_constraints(alembic_config, migration_database):
    command.upgrade(alembic_config, "head")
    now = datetime.now(UTC)
    with Session(migration_database) as session, session.begin():
        startup = Startup(
            id="s", name="Demo", category="Software", city="Oberá", description="Demo"
        )
        other = Startup(
            id="other",
            name="Otra",
            category="Software",
            city="Posadas",
            description="Demo",
        )
        job = Job(
            id="j",
            startup=startup,
            title="Backend",
            city="Oberá",
            description="Demo",
            mode="remote",
            level="junior",
            application_url="https://example.org/apply",
        )
        founder = Founder(id="f", full_name="Ada Demo")
        startup.founder_links.append(StartupFounder(founder=founder, role="CEO"))
        other.founder_links.append(StartupFounder(founder=founder, role="CTO"))
        startup.founder_requests.append(
            StartupFounderRequest(
                position=0, full_name="Ada Demo", role="CEO", authorized=True
            )
        )
        job.technologies = [
            JobTechnology(position=1, name="Python"),
            JobTechnology(position=0, name="Python"),
        ]
        session.add_all(
            [
                other,
                Submission(id="s", startup=startup, contact_email="demo@example.org"),
                Submission(
                    id="j",
                    job=job,
                    contact_email="demo@example.org",
                    status="approved",
                    published_at=now,
                ),
                AdminSession(digest="a" * 64, expires_at=now),
            ]
        )

    with Session(migration_database) as session:
        startup = session.get(Startup, "s")
        assert startup.submission.status == "pending"
        assert startup.founder_requests[0].authorized is True
        founder = startup.founder_links[0].founder
        assert {link.startup_id: link.role for link in founder.startup_links} == {
            "s": "CEO",
            "other": "CTO",
        }
        assert [tech.position for tech in startup.jobs[0].technologies] == [0, 1]
        assert startup.jobs[0].submission.published_at == now
        assert session.get(AdminSession, "a" * 64).expires_at == now

    def submission(uid, **values):
        return insert(Submission).values(
            id=uid, contact_email="demo@example.org", **values
        )

    invalid = [
        (submission("no-target"), "ck_submissions_target"),
        (submission("other", startup_id="other", job_id="j"), "ck_submissions_target"),
        (submission("wrong-id", startup_id="other"), "ck_submissions_target"),
        (submission("wrong-job-id", job_id="j"), "ck_submissions_target"),
        (
            submission("missing", startup_id="missing"),
            "fk_submissions_startup_id_startups",
        ),
        (submission("missing-job", job_id="missing-job"), "fk_submissions_job_id_jobs"),
        (
            submission("other", startup_id="other", status="approved"),
            "ck_submissions_publication",
        ),
        (
            submission(
                "other", startup_id="other", status="rejected", published_at=now
            ),
            "ck_submissions_publication",
        ),
        (
            submission("other", startup_id="other", status="invalid"),
            "ck_submissions_status",
        ),
        (
            insert(StartupFounderRequest).values(
                startup_id="other",
                position=0,
                full_name="Ada Demo",
                role="CTO",
                authorized=False,
            ),
            "ck_startup_founder_requests_authorized",
        ),
        (
            insert(JobTechnology).values(
                job_id="j", position=40, name="Python", name_folded="python"
            ),
            "ck_job_technologies_position",
        ),
        (delete(Job).where(Job.id == "j"), "fk_submissions_job_id_jobs"),
    ]
    with migration_database.begin() as conn:
        for statement, constraint in invalid:
            with pytest.raises(IntegrityError) as error, conn.begin_nested():
                conn.execute(statement)
            assert error.value.orig.diag.constraint_name == constraint
