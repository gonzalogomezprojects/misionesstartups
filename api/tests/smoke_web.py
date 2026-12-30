"""Run from the API root after a standalone web build."""

import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

from tests.db_helpers import migrated_database


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def run():
    standalone = Path("../web/.next/standalone")
    server = standalone / "web" / "server.js"
    if not server.is_file():
        server = standalone / "server.js"
    server = server.resolve(strict=True)
    api_env = os.environ.copy()
    postgres_url = api_env.get("SMOKE_POSTGRES_URL", "")
    api_env["DATABASE_URL"] = postgres_url
    password = secrets.token_urlsafe(32)
    api_port = port()
    web_port = port()
    origin = f"http://127.0.0.1:{web_port}"
    processes = []
    with tempfile.TemporaryDirectory() as temp:
        database_path = Path(temp) / "smoke.db"
        with migrated_database(
            postgres_url or f"sqlite:///{database_path}",
            smoke_postgres=bool(postgres_url),
        ):
            pass
        try:
            processes.append(
                subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        "app.main:app",
                        "--port",
                        str(api_port),
                    ],
                    env=dict(
                        api_env,
                        ADMIN_PASSWORD=password,
                        COOKIE_SECURE="false",
                        DATABASE_PATH=str(database_path),
                    ),
                )
            )
            processes.append(
                subprocess.Popen(
                    ["node", str(server)],
                    cwd=server.parent,
                    env=dict(
                        os.environ,
                        API_BASE_URL=f"http://127.0.0.1:{api_port}",
                        USE_MOCK_DATA="false",
                        PORT=str(web_port),
                        HOSTNAME="127.0.0.1",
                    ),
                )
            )
            with httpx.Client(
                base_url=origin + "/api/v1/",
                headers={"Origin": origin},
                timeout=15,
                trust_env=False,
            ) as client:
                for _ in range(80):
                    try:
                        if client.get("health").is_success:
                            break
                    except httpx.ConnectError:
                        pass
                    time.sleep(0.4)
                else:
                    raise RuntimeError("Services did not become ready")
                assert client.get("admin/submissions").status_code == 401
                client.post(
                    "admin/login", json={"password": password}
                ).raise_for_status()
                assert client.get(origin + "/admin").status_code == 200
                data = {
                    "type": "startup",
                    "contact_email": "test@example.org",
                    "payload": {
                        "name": "Test Startup",
                        "city": "Posadas",
                        "category": "Software",
                        "description": "Fictional company",
                    },
                }
                uid = (
                    client.post("submissions", json=data)
                    .raise_for_status()
                    .json()["id"]
                )
                assert (
                    client.get("admin/submissions?status=pending").json()["total"] == 1
                )
                assert client.get("startups").json()["total"] == 0
                client.post(f"admin/submissions/{uid}/approve").raise_for_status()
                assert (
                    client.get("startups").json()["items"][0]["name"] == "Test Startup"
                )
                home = client.get(origin + "/").raise_for_status()
                assert "Test Startup" in home.text
                directory = client.get(origin + "/startups").raise_for_status()
                assert "Test Startup" in directory.text
                client.post("admin/logout").raise_for_status()
                assert client.get("admin/submissions").status_code == 401
                print("Integrated smoke passed")
        finally:
            for process in reversed(processes):
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


if __name__ == "__main__":
    run()
