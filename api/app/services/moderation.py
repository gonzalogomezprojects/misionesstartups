import re
import uuid
from datetime import UTC, datetime
from typing import Literal

from app.models import (
    Founder,
    Job,
    JobTechnology,
    Startup,
    StartupFounder,
    StartupFounderRequest,
    Submission,
)
from app.repositories.submissions import SubmissionRepository
from app.schemas import FounderRequest, JobSubmission, StartupSubmission, Status
from app.utils.normalization import fold

from .common import DomainError, page_result
from .projections import job_payload, startup_profile, submitted_founders


class ModerationService:
    def __init__(self, repo: SubmissionRepository):
        self.repo = repo

    def submit(
        self,
        body: StartupSubmission | JobSubmission,
        *,
        uid: str | None = None,
        created_at: datetime | None = None,
    ) -> dict:
        uid = uid or uuid.uuid4().hex
        item = Submission(
            id=uid,
            contact_email=str(body.contact_email),
            status="pending",
            created_at=created_at or datetime.now(UTC),
        )
        if isinstance(body, JobSubmission):
            if not self.repo.startup_is_approved(body.payload.startup_id):
                raise DomainError(404, "Unknown startup")
            item.job = Job(
                id=uid,
                **body.payload.model_dump(mode="json", exclude={"technologies"}),
                technologies=[
                    JobTechnology(position=position, name=name)
                    for position, name in enumerate(body.payload.technologies)
                ],
            )
        else:
            item.startup = Startup(
                id=uid,
                **body.payload.model_dump(mode="json", exclude={"founders"}),
                founder_requests=[
                    StartupFounderRequest(
                        position=position, **person.model_dump(mode="json")
                    )
                    for position, person in enumerate(body.payload.founders)
                ],
            )
        self.repo.add(item)
        return {"id": uid, "status": "pending"}

    def decide(
        self,
        uid: str,
        status: Literal["approved", "rejected"],
        *,
        published_at: datetime | None = None,
    ) -> dict:
        item = self.repo.lock_for_review(uid)
        if item is None:
            raise DomainError(404, "Resource not found")
        if item.status != "pending":
            raise DomainError(409, "Already reviewed")
        if status == "approved":
            if item.startup is not None:
                startup = item.startup
                base = (
                    re.sub("[^a-z0-9]+", "-", fold(startup.name)).strip("-")[:110]
                    or "startup"
                )
                startup.slug = f"{base}-{uid}"
                for person in startup.founder_requests:
                    if person.authorized is True:
                        profile = FounderRequest.model_validate(
                            person, from_attributes=True
                        ).model_dump(mode="json", exclude={"authorized", "role"})
                        startup.founder_links.append(
                            StartupFounder(
                                role=person.role,
                                founder=Founder(id=uuid.uuid4().hex, **profile),
                            )
                        )
            # Set both fields after the relationships have been loaded: a lazy
            # load can autoflush, and the CHECK requires a consistent pair.
            item.published_at = published_at or datetime.now(UTC)
        item.status = status
        return {"id": uid, "status": status}

    def reviews(self, status: Status | None, page: int, size: int) -> dict:
        rows, total = self.repo.review_page(status, page, size)
        items = []
        for item in rows:
            if item.startup is not None:
                kind = "startup"
                payload = {
                    **startup_profile(item.startup),
                    "founders": submitted_founders(item.startup),
                }
            else:
                kind = "job"
                payload = job_payload(item.job)
            items.append(
                {
                    "id": item.id,
                    "type": kind,
                    "contact_email": item.contact_email,
                    "payload": payload,
                    "status": item.status,
                }
            )
        return page_result(items, total, page, size)
