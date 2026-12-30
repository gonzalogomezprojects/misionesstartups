import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import Settings

API_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def clean_settings_env(monkeypatch):
    for name in (
        "DATABASE_URL",
        "DATABASE_PATH",
        "ADMIN_PASSWORD",
        "COOKIE_SECURE",
        "ALLOW_DEMO_SEED",
    ):
        monkeypatch.delenv(name, raising=False)


def test_env_example():
    settings = Settings(_env_file=API_ROOT / ".env.example")
    assert settings.connection_url == (
        "postgresql://startups:replace-with-password@localhost:5432/startups"
    )
    assert settings.admin_password.get_secret_value() == ""
    assert settings.cookie_secure is False
    assert settings.allow_demo_seed is False


def test_process_environment_overrides_dotenv(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DATABASE_URL=postgresql://postgres:dotenv-db-password@postgres:5432/startups\n"
        "ADMIN_PASSWORD=dotenv-admin-password\n"
        "COOKIE_SECURE=false\n"
        "UNRELATED_VARIABLE=ignored\n",
        encoding="utf-8",
    )
    settings = Settings(_env_file=env_file)
    assert settings.admin_password.get_secret_value() == "dotenv-admin-password"
    assert "dotenv-db-password" in settings.connection_url
    assert settings.cookie_secure is False
    assert "dotenv-db-password" not in repr(settings)
    assert "dotenv-admin-password" not in settings.model_dump_json()

    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DATABASE_PATH", "test.db")
    monkeypatch.setenv("ADMIN_PASSWORD", "")
    monkeypatch.setenv("COOKIE_SECURE", "true")
    settings = Settings(_env_file=env_file)
    assert settings.connection_url == "sqlite:///test.db"
    assert settings.admin_password.get_secret_value() == ""
    assert settings.cookie_secure is True


def test_database_url_precedence_and_supported_formats(monkeypatch):
    assert Settings(_env_file=None).connection_url == (
        "postgresql://localhost:5432/startups"
    )
    monkeypatch.setenv("DATABASE_PATH", "fallback.db")
    assert Settings(_env_file=None).connection_url == "sqlite:///fallback.db"
    for url in (
        "sqlite:///relative.db",
        "postgres://postgres@localhost/workshop_test",
        "host=localhost dbname=workshop_test options='-c search_path=test_schema'",
    ):
        monkeypatch.setenv("DATABASE_URL", url)
        assert Settings(_env_file=None).connection_url == url


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        (
            "postgresql://postgres:dsn-secret-marker@localhost/db?invalid_option=1",
            "DSN",
        ),
        ("sqlite:///", "SQLite requires a path"),
    ],
)
def test_invalid_database_settings_hide_input(monkeypatch, url, reason):
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("ADMIN_PASSWORD", "admin-secret-marker")
    with pytest.raises(ValidationError, match=reason) as exc:
        Settings(_env_file=None)
    message = str(exc.value)
    assert url not in message
    assert "dsn-secret-marker" not in message
    assert "admin-secret-marker" not in message


@pytest.mark.parametrize(
    ("value", "cookie_secure", "allow_demo_seed"),
    [
        ("false", False, False),
        ("FALSE", False, False),
        ("0", True, False),
        ("", True, False),
        ("true", True, True),
        ("TRUE", True, False),
        (" false ", True, False),
    ],
)
def test_preserves_flag_parsing(monkeypatch, value, cookie_secure, allow_demo_seed):
    monkeypatch.setenv("COOKIE_SECURE", value)
    monkeypatch.setenv("ALLOW_DEMO_SEED", value)
    settings = Settings(_env_file=None)
    assert settings.cookie_secure is cookie_secure
    assert settings.allow_demo_seed is allow_demo_seed


def test_admin_configuration_from_dotenv(sqlite_engine, tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"DATABASE_PATH='{sqlite_engine.url.database}'\n"
        "ADMIN_PASSWORD=local-admin-password\n"
        "COOKIE_SECURE=false\n",
        encoding="utf-8",
    )
    monkeypatch.setitem(Settings.model_config, "env_file", env_file)

    from app.main import create_app

    with TestClient(create_app()) as client:
        login = client.post(
            "/api/v1/admin/login", json={"password": "local-admin-password"}
        )
        assert login.status_code == 200
        attributes = login.headers["set-cookie"].lower().split("; ")[1:]
        assert "secure" not in attributes
        assert "httponly" in attributes
        assert client.get("/api/v1/admin/submissions").status_code == 200

    monkeypatch.setenv("ADMIN_PASSWORD", "too-short")
    with TestClient(create_app()) as client:
        response = client.post("/api/v1/admin/login", json={"password": "too-short"})
        assert response.status_code == 503
        assert response.json() == {"detail": "Admin access is disabled"}
        assert "set-cookie" not in response.headers


@pytest.mark.parametrize(
    ("seed_url", "opt_in"),
    [
        (None, "true"),
        ("postgresql://postgres:dsn-secret-marker@postgres/startups", "TRUE"),
        ("postgresql://postgres:dsn-secret-marker@localhost/startups", "true"),
        (
            "postgresql://postgres:dsn-secret-marker@postgres/startups?host=localhost",
            "true",
        ),
        (
            "postgresql://postgres:dsn-secret-marker@postgres/startups?hostaddr=127.0.0.1",
            "true",
        ),
        (
            "postgresql://postgres:dsn-secret-marker@postgres/startups?invalid_option=1",
            "true",
        ),
    ],
)
def test_seed_refuses_unsafe_configuration(seed_url, opt_in):
    env = dict(os.environ, ALLOW_DEMO_SEED=opt_in, ADMIN_PASSWORD="admin-secret-marker")
    if seed_url is not None:
        env["DATABASE_URL"] = seed_url
    result = subprocess.run(
        [sys.executable, "-m", "scripts.seed"],
        cwd=API_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode != 0
    assert (
        "Run pnpm seed in local Compose only." in result.stderr
        or "DATABASE_URL is not a valid PostgreSQL DSN" in result.stderr
    )
    assert "dsn-secret-marker" not in result.stdout + result.stderr
    assert "admin-secret-marker" not in result.stdout + result.stderr
