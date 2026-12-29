"""Load fictional records in the local Compose database only."""

import json
import os

from app.models import Job, Startup
from app.repositories import Database
from app.services import PlatformService


def seed(repo):
    service = PlatformService(repo, "")
    examples = [
        ("Selva Digital", "Software", "Posadas", "Software para comercios locales."),
        ("Yerba Data", "AgTech", "Apóstoles", "Analítica agrícola para productores."),
        ("Paraná Salud", "HealthTech", "Oberá", "Herramientas digitales para salud."),
        ("Guaraní Urban", "Smart City", "Eldorado", "Movilidad y servicios urbanos."),
        ("Ruta Verde", "Turismo", "Garupá", "Experiencias turísticas digitales."),
    ]
    examples.append(
        ("Iguazú Cloud", "Software", "Posadas", "Herramientas de gestión para pymes.")
    )
    descriptions = [
        (
            "Stock disperso entre varias sucursales",
            "Inventario compartido con alertas de reposición",
        ),
        (
            "Falta de datos de humedad en el yerbal",
            "Sensores y pronósticos para ajustar el riego",
        ),
        (
            "Demoras para conseguir turnos médicos",
            "Agenda coordinada entre centros de atención",
        ),
        (
            "Dificultad para planificar viajes urbanos",
            "Seguimiento del transporte en tiempo real",
        ),
        (
            "Poca visibilidad de circuitos rurales",
            "Guías y reservas para viajes de naturaleza",
        ),
        (
            "Facturas repartidas entre planillas",
            "Registro en la nube con reportes mensuales",
        ),
    ]
    people = [
        "Luz Demo",
        "Nicolás Demo",
        "Celia Demo",
        "Laura Demo",
        "Jorge Demo",
        "Mar Demo",
    ]
    rows = [
        r
        for r in repo.rows("startup", "approved")
        if r["contact_email"] == "demo@example.org"
        and r["payload"]["description"].startswith("[Ejemplo ficticio]")
    ]
    jobs = repo.rows("job")
    for i, (name, category, city, description) in enumerate(examples):
        existing = next((r for r in rows if r["payload"]["name"] == name), None)
        uid = existing["id"] if existing else f"demo-company-{i}"
        if not existing and repo.get(uid):
            continue
        payload = Startup(
            name=name,
            city=city,
            category=category,
            description="[Ejemplo ficticio] " + description,
            stage=["Semilla", "En expansión", "Idea"][i % 3],
            problem=descriptions[i][0],
            solution=descriptions[i][1],
            short_description=description,
            website=f"https://example.org/demo/{i}",
            founded_year=2020 + i,
            geographic_scope="Misiones",
        ).model_dump(mode="json", exclude_none=True)
        if existing:
            repo.execute(
                "UPDATE submissions SET payload=? WHERE id=?",
                (json.dumps({**payload, **existing["payload"]}), uid),
            )
        else:
            repo.add(uid, "startup", "demo@example.org", payload)
            service.decide(uid, "approved")
        for index in [0, 1] if i == 0 else [i]:
            repo.link_founder(
                uid,
                f"demo-founder-{index}",
                {
                    "full_name": people[index],
                    "role": "CTO" if index != i else "CEO",
                    "professional_bio": "Perfil ficticio del taller de tecnología de Misiones.",
                },
            )
        jid = f"demo-job-{i}"
        if not repo.get(jid) and not any(
            r["payload"]["startup_id"] == uid for r in jobs
        ):
            job = Job(
                startup_id=uid,
                title="Desarrollador/a Full Stack",
                description="[Ejemplo ficticio] Desarrollo de productos digitales.",
                city=city,
                mode="hybrid",
                level="mid",
                technologies=["TypeScript", "Python"],
                application_url="https://example.org/postulacion",
            )
            repo.add(jid, "job", "demo@example.org", job.model_dump(mode="json"))
            service.decide(jid, "approved")


if __name__ == "__main__":
    from urllib.parse import urlparse

    url = os.environ["DATABASE_URL"]
    if (
        urlparse(url).hostname != "postgres"
        or os.environ.get("ALLOW_DEMO_SEED") != "true"
    ):
        raise SystemExit("Run pnpm seed in local Compose only.")
    with Database(url).transaction() as repo:
        seed(repo)
    print("Demo data ready")
