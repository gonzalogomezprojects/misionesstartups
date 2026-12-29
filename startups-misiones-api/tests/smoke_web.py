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


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def run():
    server = Path("../startups-misiones-web/.next/standalone/server.js").resolve(
        strict=True
    )
    password = secrets.token_urlsafe(32)
    api_port = port()
    web_port = port()
    origin = f"http://127.0.0.1:{web_port}"
    processes = []
    with tempfile.TemporaryDirectory() as temp:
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
                        os.environ,
                        ADMIN_PASSWORD=password,
                        COOKIE_SECURE="false",
                        DATABASE_PATH=str(Path(temp) / "smoke.db"),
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
                assert "Test Startup" in client.get(origin + "/startups").text
                client.post("admin/logout").raise_for_status()
                assert client.get("admin/submissions").status_code == 401
                print("Integrated smoke passed")
        finally:
            for process in processes:
                process.terminate()
                process.wait(timeout=10)


if __name__ == "__main__":
    run()
