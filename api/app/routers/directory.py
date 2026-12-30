from fastapi import APIRouter

from ..dependencies import DirectoryDep, Paging
from ..schemas import DirectoryPage, Level, Mode, PublicStartup

router = APIRouter()


@router.get("/health")
def health(svc: DirectoryDep):
    svc.check_available()
    return {"status": "ok"}


@router.get("/sectors", response_model=list[str])
def sectors(svc: DirectoryDep):
    return svc.sectors()


@router.get("/startups", response_model=DirectoryPage, response_model_exclude_none=True)
def startups(
    pages: Paging,
    svc: DirectoryDep,
    q: str = "",
    category: str = "",
    stage: str = "",
    city: str = "",
):
    return svc.startups(*pages, q=q, category=category, stage=stage, city=city)


@router.get(
    "/startups/{slug}", response_model=PublicStartup, response_model_exclude_none=True
)
def startup(slug: str, svc: DirectoryDep):
    return svc.startup(slug)


@router.get("/jobs")
def jobs(
    pages: Paging,
    svc: DirectoryDep,
    q: str = "",
    city: str = "",
    mode: Mode | None = None,
    level: Level | None = None,
    startup_id: str = "",
):
    return svc.jobs(
        *pages, q=q, city=city, mode=mode, level=level, startup_id=startup_id
    )


@router.get("/jobs/{id}")
def job(id: str, svc: DirectoryDep):
    return svc.job(id)
