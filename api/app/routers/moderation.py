from typing import Annotated

from fastapi import APIRouter, Body

from ..dependencies import AuthorizedKey, ModerationDep, Paging
from ..schemas import JobSubmission, StartupSubmission, Status

public_router = APIRouter()
admin_router = APIRouter(prefix="/admin/submissions")


@public_router.post("/submissions", status_code=201)
def submit(
    body: Annotated[StartupSubmission | JobSubmission, Body(discriminator="type")],
    svc: ModerationDep,
):
    return svc.submit(body)


@admin_router.get("")
def reviews(
    pages: Paging, key: AuthorizedKey, svc: ModerationDep, status: Status | None = None
):
    return svc.reviews(status, *pages)


@admin_router.post("/{id}/approve")
def approve(id: str, key: AuthorizedKey, svc: ModerationDep):
    return svc.decide(id, "approved")


@admin_router.post("/{id}/reject")
def reject(id: str, key: AuthorizedKey, svc: ModerationDep):
    return svc.decide(id, "rejected")
