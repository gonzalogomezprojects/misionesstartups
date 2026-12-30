from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Job, Startup, Submission
from app.schemas import Status


class SubmissionRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, submission: Submission) -> None:
        self.session.add(submission)

    def startup_is_approved(self, uid: str) -> bool:
        return (
            self.session.scalar(
                select(Submission.startup_id).where(
                    Submission.startup_id == uid, Submission.status == "approved"
                )
            )
            is not None
        )

    def lock_for_review(self, uid: str) -> Submission | None:
        # Only lock the moderation row. The second reviewer reads the committed status.
        query = (
            select(Submission)
            .where(Submission.id == uid)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.session.scalar(query)

    def review_page(
        self, status: Status | None, page: int, size: int
    ) -> tuple[Sequence[Submission], int]:
        query = select(Submission)
        if status is not None:
            query = query.where(Submission.status == status)
        total = self.session.execute(
            query.with_only_columns(func.count(), maintain_column_froms=True)
        ).scalar_one()
        query = (
            query.order_by(Submission.created_at.desc(), Submission.id)
            .limit(size)
            .offset((page - 1) * size)
            .options(
                joinedload(Submission.startup).selectinload(Startup.founder_requests),
                joinedload(Submission.job).selectinload(Job.technologies),
            )
        )
        return self.session.scalars(query).all(), total
