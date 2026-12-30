from datetime import UTC

from app.repositories.directory import DirectoryRepository, JobCard, StartupCard

from .common import DomainError, page_result
from .projections import job_payload, public_founder, startup_profile


class DirectoryService:
    def __init__(self, repo: DirectoryRepository):
        self.repo = repo

    def check_available(self) -> None:
        self.repo.check_available()

    def sectors(self) -> list[str]:
        return list(self.repo.sectors())

    def startups(
        self, page: int, size: int, *, q: str, category: str, stage: str, city: str
    ) -> dict:
        rows, total = self.repo.startup_page(
            page, size, q=q, category=category, stage=stage, city=city
        )
        return page_result([startup_card(row) for row in rows], total, page, size)

    def startup(self, slug: str) -> dict:
        row = self.repo.startup_by_slug(slug)
        if row is None:
            raise DomainError(404, "Resource not found")
        return startup_card(row)

    def jobs(
        self,
        page: int,
        size: int,
        *,
        q: str,
        city: str,
        mode: str | None,
        level: str | None,
        startup_id: str,
    ) -> dict:
        rows, total = self.repo.job_page(
            page, size, q=q, city=city, mode=mode, level=level, startup_id=startup_id
        )
        return page_result([job_card(row) for row in rows], total, page, size)

    def job(self, uid: str) -> dict:
        row = self.repo.job_by_id(uid)
        if row is None:
            raise DomainError(404, "Resource not found")
        return job_card(row)


def startup_card(row: StartupCard) -> dict:
    startup, active_jobs = row
    return {
        **startup_profile(startup),
        "id": startup.id,
        "slug": startup.slug,
        "active_jobs": active_jobs,
        "founders": [public_founder(link) for link in startup.founder_links],
    }


def job_card(row: JobCard) -> dict:
    job, startup_name, startup_slug, published = row
    if published.tzinfo is None:  # SQLite's timestamp round-trip is naive.
        published = published.replace(tzinfo=UTC)
    return {
        **job_payload(job),
        "id": job.id,
        "published_at": published.astimezone(UTC).isoformat(),
        "startup_name": startup_name,
        "startup_slug": startup_slug,
    }
