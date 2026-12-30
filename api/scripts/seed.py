"""Load fictional records in the local Compose database only."""

from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

from psycopg.conninfo import conninfo_to_dict
from sqlalchemy.orm import Session

from app.config import Settings
from app.db import make_engine, make_session_factory
from app.models import Founder, StartupFounder, Submission
from app.repositories.submissions import SubmissionRepository
from app.schemas import Job, JobSubmission, Startup, StartupSubmission
from app.services.moderation import ModerationService


def seed(session: Session) -> None:
    service = ModerationService(SubmissionRepository(session))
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
    for i, (name, category, city, description) in enumerate(examples):
        uid = f"demo-company-{i}"
        if session.get(Submission, uid) is not None:
            continue
        stamp = datetime(2025, 1, 1, tzinfo=UTC) + timedelta(days=i)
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
        )
        service.submit(
            StartupSubmission(
                type="startup", contact_email="demo@example.org", payload=payload
            ),
            uid=uid,
            created_at=stamp,
        )
        service.decide(uid, "approved", published_at=stamp)
        startup = session.get(Submission, uid).startup
        # The fixture models a shared identity explicitly, never by matching names.
        for index in [0, 1] if i == 0 else [i]:
            founder_id = f"demo-founder-{index}"
            founder = session.get(Founder, founder_id) or Founder(
                id=founder_id,
                full_name=people[index],
                professional_bio="Perfil ficticio del taller de tecnología de Misiones.",
            )
            startup.founder_links.append(
                StartupFounder(founder=founder, role="CTO" if index != i else "CEO")
            )
        jid = f"demo-job-{i}"
        if session.get(Submission, jid) is None:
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
            stamp += timedelta(hours=1)
            service.submit(
                JobSubmission(
                    type="job", contact_email="demo@example.org", payload=job
                ),
                uid=jid,
                created_at=stamp,
            )
            service.decide(jid, "approved", published_at=stamp)


if __name__ == "__main__":
    # Only the process environment can opt in, not a local .env file.
    settings = Settings(_env_file=None)
    url = settings.connection_url
    if not settings.allow_demo_seed or urlparse(url).hostname != "postgres":
        raise SystemExit("Run pnpm seed in local Compose only.")
    target = conninfo_to_dict(url)
    if target.get("host") != "postgres" or "hostaddr" in target:
        raise SystemExit("Run pnpm seed in local Compose only.")
    engine = make_engine(url)
    try:
        with make_session_factory(engine).begin() as session:
            seed(session)
    finally:
        engine.dispose()
    print("Demo data ready")
