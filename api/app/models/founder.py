from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .startup import Startup


class Founder(Base):
    __tablename__ = "founders"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150))
    photo_url: Mapped[str | None] = mapped_column(Text)
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    github_url: Mapped[str | None] = mapped_column(Text)
    specialization: Mapped[str | None] = mapped_column(String(150))
    professional_bio: Mapped[str | None] = mapped_column(Text)

    startup_links: Mapped[list[StartupFounder]] = relationship(
        back_populates="founder", passive_deletes="all"
    )


class StartupFounder(Base):
    __tablename__ = "startup_founders"

    startup_id: Mapped[str] = mapped_column(
        ForeignKey("startups.id", ondelete="CASCADE"), primary_key=True
    )
    founder_id: Mapped[str] = mapped_column(
        ForeignKey("founders.id", ondelete="RESTRICT"), primary_key=True, index=True
    )
    role: Mapped[str] = mapped_column(String(150))

    startup: Mapped[Startup] = relationship(back_populates="founder_links")
    founder: Mapped[Founder] = relationship(back_populates="startup_links")


class StartupFounderRequest(Base):
    __tablename__ = "startup_founder_requests"
    __table_args__ = (
        CheckConstraint("position BETWEEN 0 AND 14", name="position"),
        CheckConstraint("authorized IS TRUE", name="authorized"),
    )

    startup_id: Mapped[str] = mapped_column(
        ForeignKey("startups.id", ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150))
    role: Mapped[str] = mapped_column(String(150))
    authorized: Mapped[bool]
    photo_url: Mapped[str | None] = mapped_column(Text)
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    github_url: Mapped[str | None] = mapped_column(Text)
    specialization: Mapped[str | None] = mapped_column(String(150))
    professional_bio: Mapped[str | None] = mapped_column(Text)

    startup: Mapped[Startup] = relationship(back_populates="founder_requests")
