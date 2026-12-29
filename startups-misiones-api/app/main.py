import os
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import APIRouter, Body, Cookie, Depends, FastAPI, Query, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .models import (
    DirectoryPage,
    JobSubmission,
    Level,
    Login,
    Mode,
    PublicStartup,
    StartupSubmission,
    Status,
)
from .repositories import Database
from .services import TTL, DomainError, PlatformService, paginate


def create_app():
    url = os.getenv("DATABASE_URL") or (
        "sqlite:///" + os.environ["DATABASE_PATH"]
        if "DATABASE_PATH" in os.environ
        else "postgresql://localhost:5432/startups"
    )
    if not url:
        raise RuntimeError("DATABASE_URL is required")
    database = Database(url)
    password = os.getenv("ADMIN_PASSWORD", "")
    secure = os.getenv("COOKIE_SECURE", "true").lower() != "false"

    @asynccontextmanager
    async def lifespan(app):
        database.initialize()
        yield

    api = FastAPI(title="Startups Misiones", lifespan=lifespan)
    routes = APIRouter(prefix="/api/v1")

    @api.exception_handler(DomainError)
    async def domain_error(request, exc):
        return JSONResponse(status_code=exc.status, content={"detail": exc.detail})

    @api.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {"loc": error["loc"], "type": error["type"]}
                    for error in exc.errors()
                ]
            },
        )

    def service():
        with database.transaction() as repo:
            yield PlatformService(repo, password)

    def authorized(
        response: Response,
        admin_session: str = Cookie(""),
        svc=Depends(service, scope="function"),
    ):
        response.headers["Cache-Control"] = "private, no-store"
        return svc.authorize(admin_session)

    def paging(
        page: int = Query(1, ge=1, le=1000000), page_size: int = Query(20, ge=1, le=100)
    ):
        return page, page_size

    @routes.get("/health")
    def health(svc=Depends(service, scope="function")):
        svc.repo.execute("SELECT 1 FROM submissions LIMIT 1")
        return {"status": "ok"}

    @routes.get("/sectors", response_model=list[str])
    def sectors(svc=Depends(service, scope="function")):
        return sorted({s["category"] for s in svc.public("startup", {})})

    @routes.get(
        "/startups", response_model=DirectoryPage, response_model_exclude_none=True
    )
    def startups(
        q: str = "",
        category: str = "",
        stage: str = "",
        city: str = "",
        pages=Depends(paging),
        svc=Depends(service, scope="function"),
    ):
        return paginate(
            svc.public(
                "startup", {"q": q, "category": category, "stage": stage, "city": city}
            ),
            *pages,
        )

    @routes.get(
        "/startups/{slug}",
        response_model=PublicStartup,
        response_model_exclude_none=True,
    )
    def startup(slug: str, svc=Depends(service, scope="function")):
        return svc.detail("startup", slug)

    @routes.get("/jobs")
    def jobs(
        q: str = "",
        city: str = "",
        mode: Mode | None = None,
        level: Level | None = None,
        startup_id: str = "",
        pages=Depends(paging),
        svc=Depends(service, scope="function"),
    ):
        return paginate(
            svc.public(
                "job",
                {
                    "q": q,
                    "city": city,
                    "mode": mode,
                    "level": level,
                    "startup_id": startup_id,
                },
            ),
            *pages,
        )

    @routes.get("/jobs/{id}")
    def job(id: str, svc=Depends(service, scope="function")):
        return svc.detail("job", id)

    @routes.post("/submissions", status_code=201)
    def submit(
        body: Annotated[StartupSubmission | JobSubmission, Body(discriminator="type")],
        svc=Depends(service, scope="function"),
    ):
        return svc.submit(body)

    @routes.post("/admin/login")
    def login(body: Login, response: Response, svc=Depends(service, scope="function")):
        token = svc.login(body.password)
        response.set_cookie(
            "admin_session",
            token,
            httponly=True,
            secure=secure,
            samesite="strict",
            max_age=TTL,
        )
        response.headers["Cache-Control"] = "private, no-store"
        return {"ok": True}

    @routes.post("/admin/logout")
    def logout(
        response: Response,
        key=Depends(authorized),
        svc=Depends(service, scope="function"),
    ):
        svc.repo.session_delete(key)
        response.delete_cookie(
            "admin_session", httponly=True, secure=secure, samesite="strict"
        )
        return {"ok": True}

    @routes.get("/admin/submissions")
    def reviews(
        status: Status | None = None,
        pages=Depends(paging),
        key=Depends(authorized),
        svc=Depends(service, scope="function"),
    ):
        items = [
            {k: row[k] for k in ("id", "type", "contact_email", "payload", "status")}
            for row in svc.repo.rows(status=status)
        ]
        return paginate(items, *pages)

    @routes.post("/admin/submissions/{id}/approve")
    def approve(
        id: str, key=Depends(authorized), svc=Depends(service, scope="function")
    ):
        return svc.decide(id, "approved")

    @routes.post("/admin/submissions/{id}/reject")
    def reject(
        id: str, key=Depends(authorized), svc=Depends(service, scope="function")
    ):
        return svc.decide(id, "rejected")

    api.include_router(routes)
    return api


app = create_app()
