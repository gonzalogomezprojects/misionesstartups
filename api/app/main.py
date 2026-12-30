from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .config import Settings
from .db import make_engine, make_session_factory
from .routers import auth, directory, moderation
from .services.common import DomainError


def create_app() -> FastAPI:
    settings = Settings()
    engine = make_engine(settings.connection_url)
    session_factory = make_session_factory(engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        try:
            yield
        finally:
            engine.dispose()

    api = FastAPI(title="Startups Misiones", lifespan=lifespan)
    api.state.settings = settings
    api.state.session_factory = session_factory

    @api.exception_handler(DomainError)
    async def domain_error(request: Request, exc: DomainError):
        return JSONResponse(status_code=exc.status, content={"detail": exc.detail})

    @api.exception_handler(RequestValidationError)
    async def invalid(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {"loc": error["loc"], "type": error["type"]}
                    for error in exc.errors()
                ]
            },
        )

    routes = APIRouter(prefix="/api/v1")
    routes.include_router(directory.router)
    routes.include_router(moderation.public_router)
    routes.include_router(auth.router)
    routes.include_router(moderation.admin_router)
    api.include_router(routes)
    return api


app = create_app()
