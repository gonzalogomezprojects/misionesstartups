from collections.abc import Iterator
from typing import Annotated

from fastapi import Cookie, Depends, Query, Request, Response
from sqlalchemy.orm import Session

from .config import Settings
from .repositories.directory import DirectoryRepository
from .repositories.sessions import SessionRepository
from .repositories.submissions import SubmissionRepository
from .services.auth import AuthService
from .services.directory import DirectoryService
from .services.moderation import ModerationService

ADMIN_CACHE_CONTROL = "private, no-store"


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory.begin() as session:
        yield session


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


SessionDep = Annotated[Session, Depends(get_session, scope="function")]
SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_directory_service(session: SessionDep) -> DirectoryService:
    return DirectoryService(DirectoryRepository(session))


def get_moderation_service(session: SessionDep) -> ModerationService:
    return ModerationService(SubmissionRepository(session))


def get_auth_service(session: SessionDep, settings: SettingsDep) -> AuthService:
    return AuthService(
        SessionRepository(session), settings.admin_password.get_secret_value()
    )


DirectoryDep = Annotated[DirectoryService, Depends(get_directory_service)]
ModerationDep = Annotated[ModerationService, Depends(get_moderation_service)]
AuthDep = Annotated[AuthService, Depends(get_auth_service)]


def authorized(response: Response, svc: AuthDep, admin_session: str = Cookie("")):
    response.headers["Cache-Control"] = ADMIN_CACHE_CONTROL
    return svc.authorize(admin_session)


def paging(
    page: int = Query(1, ge=1, le=1000000), page_size: int = Query(20, ge=1, le=100)
):
    return page, page_size


AuthorizedKey = Annotated[str, Depends(authorized)]
Paging = Annotated[tuple[int, int], Depends(paging)]
