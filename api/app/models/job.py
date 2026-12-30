from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, SmallInteger, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.utils.normalization import fold

from .base import Base

if TYPE_CHECKING:
    from .startup import Startup
    from .submission import Submission


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint("mode IN ('remote', 'hybrid', 'onsite')", name="mode"),
        CheckConstraint("level IN ('junior', 'mid', 'senior')", name="level"),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    startup_id: Mapped[str] = mapped_column(
        ForeignKey("startups.id", ondelete="RESTRICT"), index=True
    )
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    city: Mapped[str] = mapped_column(String(150))
    mode: Mapped[str] = mapped_column(Text)
    level: Mapped[str] = mapped_column(Text)
    application_url: Mapped[str] = mapped_column(Text)

    title_folded: Mapped[str] = mapped_column(Text)
    city_folded: Mapped[str] = mapped_column(Text)

    startup: Mapped[Startup] = relationship(back_populates="jobs")
    submission: Mapped[Submission | None] = relationship(
        back_populates="job", passive_deletes="all"
    )
    technologies: Mapped[list[JobTechnology]] = relationship(
        back_populates="job",
        order_by="JobTechnology.position",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class JobTechnology(Base):
    __tablename__ = "job_technologies"
    __table_args__ = (CheckConstraint("position BETWEEN 0 AND 39", name="position"),)

    job_id: Mapped[str] = mapped_column(
        ForeignKey("jobs.id", ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    name_folded: Mapped[str] = mapped_column(Text)

    job: Mapped[Job] = relationship(back_populates="technologies")


@event.listens_for(Job, "before_insert")
@event.listens_for(Job, "before_update")
def _fold_job(_mapper, _connection, job: Job) -> None:
    job.title_folded = fold(job.title)
    job.city_folded = fold(job.city)


@event.listens_for(JobTechnology, "before_insert")
@event.listens_for(JobTechnology, "before_update")
def _fold_technology(_mapper, _connection, technology: JobTechnology) -> None:
    technology.name_folded = fold(technology.name)
