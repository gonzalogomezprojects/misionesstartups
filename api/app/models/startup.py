from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, SmallInteger, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.utils.normalization import fold

from .base import Base

if TYPE_CHECKING:
    from .founder import StartupFounder, StartupFounderRequest
    from .job import Job
    from .submission import Submission


class Startup(Base):
    __tablename__ = "startups"
    __table_args__ = (
        CheckConstraint("founded_year BETWEEN 1800 AND 2100", name="founded_year"),
    )

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    slug: Mapped[str | None] = mapped_column(Text, unique=True)
    name: Mapped[str] = mapped_column(String(150))
    category: Mapped[str] = mapped_column(String(150))
    city: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    website: Mapped[str | None] = mapped_column(Text)
    logo_url: Mapped[str | None] = mapped_column(Text)
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    instagram_url: Mapped[str | None] = mapped_column(Text)
    github_url: Mapped[str | None] = mapped_column(Text)
    short_description: Mapped[str | None] = mapped_column(String(150))
    stage: Mapped[str | None] = mapped_column(String(150))
    geographic_scope: Mapped[str | None] = mapped_column(String(150))
    founded_year: Mapped[int | None] = mapped_column(SmallInteger)
    problem: Mapped[str | None] = mapped_column(Text)
    solution: Mapped[str | None] = mapped_column(Text)
    target_users: Mapped[str | None] = mapped_column(Text)
    value_proposition: Mapped[str | None] = mapped_column(Text)

    id_folded: Mapped[str] = mapped_column(Text)
    name_folded: Mapped[str] = mapped_column(Text)
    category_folded: Mapped[str] = mapped_column(Text)
    city_folded: Mapped[str] = mapped_column(Text)
    stage_folded: Mapped[str] = mapped_column(Text)
    search_folded: Mapped[str] = mapped_column(Text)

    submission: Mapped[Submission | None] = relationship(
        back_populates="startup", passive_deletes="all"
    )
    jobs: Mapped[list[Job]] = relationship(
        back_populates="startup", passive_deletes="all"
    )
    founder_requests: Mapped[list[StartupFounderRequest]] = relationship(
        back_populates="startup",
        order_by="StartupFounderRequest.position",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    founder_links: Mapped[list[StartupFounder]] = relationship(
        back_populates="startup",
        order_by="StartupFounder.founder_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


@event.listens_for(Startup, "before_insert")
@event.listens_for(Startup, "before_update")
def _fold_startup(_mapper, _connection, startup: Startup) -> None:
    startup.id_folded = fold(startup.id)
    startup.name_folded = fold(startup.name)
    startup.category_folded = fold(startup.category)
    startup.city_folded = fold(startup.city)
    startup.stage_folded = fold(startup.stage)
    startup.search_folded = fold(
        " ".join(
            part or "" for part in (startup.name, startup.description, startup.problem)
        )
    )
