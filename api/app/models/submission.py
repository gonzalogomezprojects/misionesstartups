from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .job import Job
    from .startup import Startup


class Submission(Base):
    __tablename__ = "submissions"
    __table_args__ = (
        # Explicit NULL guards keep an unknown comparison from passing the CHECK.
        CheckConstraint(
            "(startup_id IS NOT NULL AND job_id IS NULL AND startup_id = id) OR "
            "(job_id IS NOT NULL AND startup_id IS NULL AND job_id = id)",
            name="target",
        ),
        CheckConstraint("status IN ('pending', 'approved', 'rejected')", name="status"),
        CheckConstraint(
            "(status = 'approved') = (published_at IS NOT NULL)",
            name="publication",
        ),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    startup_id: Mapped[str | None] = mapped_column(
        ForeignKey("startups.id", ondelete="RESTRICT"), unique=True
    )
    job_id: Mapped[str | None] = mapped_column(
        ForeignKey("jobs.id", ondelete="RESTRICT"), unique=True
    )
    contact_email: Mapped[str] = mapped_column(String(254))
    status: Mapped[str] = mapped_column(Text, server_default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    startup: Mapped[Startup | None] = relationship(back_populates="submission")
    job: Mapped[Job | None] = relationship(back_populates="submission")


Index(
    "ix_submissions_review_queue",
    Submission.status,
    Submission.created_at.desc(),
    Submission.id,
)
