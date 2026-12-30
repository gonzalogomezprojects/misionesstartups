from collections.abc import Sequence
from datetime import datetime

from sqlalchemy import false, func, literal, select
from sqlalchemy.dialects.postgresql import aggregate_order_by
from sqlalchemy.orm import Session, aliased, selectinload

from app.models import Job, JobTechnology, Startup, StartupFounder, Submission
from app.utils.normalization import fold

StartupCard = tuple[Startup, int]
JobCard = tuple[Job, str, str | None, datetime]


class DirectoryRepository:
    def __init__(self, session: Session):
        self.session = session
        self.postgres = session.get_bind().dialect.name == "postgresql"
        # Python sorts strings by code point, independently of the database locale.
        self.binary_collation = "C" if self.postgres else "BINARY"

    def check_available(self) -> None:
        self.session.execute(select(Startup.search_folded).limit(1))

    def sectors(self) -> Sequence[str]:
        category = Startup.category.collate(self.binary_collation)
        query = (
            select(category)
            .join(Startup.submission)
            .where(Submission.status == "approved")
            .distinct()
            .order_by(category)
        )
        return self.session.scalars(query).all()

    @staticmethod
    def _approved_startups():
        return (
            select(Startup)
            .join(Startup.submission)
            .where(Submission.status == "approved")
        )

    @staticmethod
    def _with_startup_card(query):
        active_jobs = (
            select(func.count())
            .select_from(Job)
            .join(Job.submission)
            .where(Job.startup_id == Startup.id, Submission.status == "approved")
            .correlate(Startup)
            .scalar_subquery()
        )
        return query.add_columns(active_jobs.label("active_jobs")).options(
            selectinload(Startup.founder_links).joinedload(StartupFounder.founder)
        )

    def startup_page(
        self, page: int, size: int, *, q: str, category: str, stage: str, city: str
    ) -> tuple[Sequence[StartupCard], int]:
        query = self._approved_startups()
        for column, value in (
            (Startup.category_folded, category),
            (Startup.stage_folded, stage),
            (Startup.city_folded, city),
        ):
            if value:
                query = query.where(self._equals(column, fold(value)))
        needle = fold(q).strip()
        if needle:
            query = query.where(self._contains(Startup.search_folded, needle))
        total = self._count(query)
        query = (
            self._with_startup_card(query)
            .order_by(
                Startup.name_folded.collate(self.binary_collation),
                Submission.created_at.desc(),
                Submission.id,
            )
            .limit(size)
            .offset((page - 1) * size)
        )
        return self.session.execute(query).tuples().all(), total

    def startup_by_slug(self, slug: str) -> StartupCard | None:
        query = self._approved_startups().where(self._equals(Startup.slug, slug))
        return (
            self.session.execute(self._with_startup_card(query)).tuples().one_or_none()
        )

    @staticmethod
    def _approved_jobs():
        company_review = aliased(Submission, name="company_review")
        return (
            select(Job, Startup.name, Startup.slug, Submission.published_at)
            .select_from(Job)
            .join(Job.submission)
            .join(Job.startup)
            .join(company_review, company_review.startup_id == Startup.id)
            .where(Submission.status == "approved", company_review.status == "approved")
        )

    def job_page(
        self,
        page: int,
        size: int,
        *,
        q: str,
        city: str,
        mode: str | None,
        level: str | None,
        startup_id: str,
    ) -> tuple[Sequence[JobCard], int]:
        query = self._approved_jobs()
        for column, value in (
            (Job.city_folded, city),
            (Job.mode, mode),
            (Job.level, level),
            (Startup.id_folded, startup_id),
        ):
            if value:
                query = query.where(self._equals(column, fold(value)))
        needle = fold(q).strip()
        if needle:
            # Search can span title, company name and consecutive technologies.
            searchable = (
                Job.title_folded
                + " "
                + Startup.name_folded
                + func.coalesce(literal(" ") + self._ordered_technologies(), "")
            )
            query = query.where(self._contains(searchable, needle))
        total = self._count(query)
        query = (
            query.options(selectinload(Job.technologies))
            .order_by(
                Submission.published_at.desc(),
                Submission.created_at.desc(),
                Submission.id,
            )
            .limit(size)
            .offset((page - 1) * size)
        )
        return self.session.execute(query).tuples().all(), total

    def job_by_id(self, uid: str) -> JobCard | None:
        query = (
            self._approved_jobs()
            .where(self._equals(Job.id, uid))
            .options(selectinload(Job.technologies))
        )
        return self.session.execute(query).tuples().one_or_none()

    def _ordered_technologies(self):
        if self.postgres:
            values = func.string_agg(
                JobTechnology.name_folded,
                aggregate_order_by(literal(" "), JobTechnology.position),
            )
            return (
                select(values)
                .where(JobTechnology.job_id == Job.id)
                .correlate(Job)
                .scalar_subquery()
            )
        ordered = (
            select(JobTechnology.name_folded)
            .where(JobTechnology.job_id == Job.id)
            .order_by(JobTechnology.position)
            .correlate(Job)
            .subquery()
        )
        return select(func.group_concat(ordered.c.name_folded, " ")).scalar_subquery()

    def _count(self, query) -> int:
        count_query = query.with_only_columns(func.count(), maintain_column_froms=True)
        return self.session.execute(count_query).scalar_one()

    def _equals(self, column, value: str):
        # PostgreSQL text cannot contain NUL: such input can never match a row.
        return false() if self.postgres and "\x00" in value else column == value

    def _contains(self, column, needle: str):
        if self.postgres:
            return false() if "\x00" in needle else func.strpos(column, needle) > 0
        return func.instr(column, needle) > 0
