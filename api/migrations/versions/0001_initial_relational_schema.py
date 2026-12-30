"""initial relational schema"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Alembic may create its version table before calling this revision.
    occupied = set(sa.inspect(op.get_bind()).get_table_names()) - {"alembic_version"}
    if occupied:
        raise RuntimeError("Revision 0001 requires an empty PostgreSQL schema.")

    op.create_table(
        "founders",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("photo_url", sa.Text(), nullable=True),
        sa.Column("linkedin_url", sa.Text(), nullable=True),
        sa.Column("github_url", sa.Text(), nullable=True),
        sa.Column("specialization", sa.String(length=150), nullable=True),
        sa.Column("professional_bio", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_founders")),
    )
    op.create_table(
        "sessions",
        sa.Column("digest", sa.String(length=64), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("digest", name=op.f("pk_sessions")),
    )
    op.create_index(
        op.f("ix_sessions_expires_at"), "sessions", ["expires_at"], unique=False
    )
    op.create_table(
        "startups",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("slug", sa.Text(), nullable=True),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("category", sa.String(length=150), nullable=False),
        sa.Column("city", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("website", sa.Text(), nullable=True),
        sa.Column("logo_url", sa.Text(), nullable=True),
        sa.Column("linkedin_url", sa.Text(), nullable=True),
        sa.Column("instagram_url", sa.Text(), nullable=True),
        sa.Column("github_url", sa.Text(), nullable=True),
        sa.Column("short_description", sa.String(length=150), nullable=True),
        sa.Column("stage", sa.String(length=150), nullable=True),
        sa.Column("geographic_scope", sa.String(length=150), nullable=True),
        sa.Column("founded_year", sa.SmallInteger(), nullable=True),
        sa.Column("problem", sa.Text(), nullable=True),
        sa.Column("solution", sa.Text(), nullable=True),
        sa.Column("target_users", sa.Text(), nullable=True),
        sa.Column("value_proposition", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "founded_year BETWEEN 1800 AND 2100", name=op.f("ck_startups_founded_year")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_startups")),
        sa.UniqueConstraint("slug", name=op.f("uq_startups_slug")),
    )
    op.create_table(
        "jobs",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("startup_id", sa.Text(), nullable=False),
        sa.Column("title", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("city", sa.String(length=150), nullable=False),
        sa.Column("mode", sa.Text(), nullable=False),
        sa.Column("level", sa.Text(), nullable=False),
        sa.Column("application_url", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "level IN ('junior', 'mid', 'senior')", name=op.f("ck_jobs_level")
        ),
        sa.CheckConstraint(
            "mode IN ('remote', 'hybrid', 'onsite')", name=op.f("ck_jobs_mode")
        ),
        sa.ForeignKeyConstraint(
            ["startup_id"],
            ["startups.id"],
            name=op.f("fk_jobs_startup_id_startups"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_jobs")),
    )
    op.create_index(op.f("ix_jobs_startup_id"), "jobs", ["startup_id"], unique=False)
    op.create_table(
        "startup_founder_requests",
        sa.Column("startup_id", sa.Text(), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("full_name", sa.String(length=150), nullable=False),
        sa.Column("role", sa.String(length=150), nullable=False),
        sa.Column("authorized", sa.Boolean(), nullable=False),
        sa.Column("photo_url", sa.Text(), nullable=True),
        sa.Column("linkedin_url", sa.Text(), nullable=True),
        sa.Column("github_url", sa.Text(), nullable=True),
        sa.Column("specialization", sa.String(length=150), nullable=True),
        sa.Column("professional_bio", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "authorized IS TRUE", name=op.f("ck_startup_founder_requests_authorized")
        ),
        sa.CheckConstraint(
            "position BETWEEN 0 AND 14",
            name=op.f("ck_startup_founder_requests_position"),
        ),
        sa.ForeignKeyConstraint(
            ["startup_id"],
            ["startups.id"],
            name=op.f("fk_startup_founder_requests_startup_id_startups"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "startup_id", "position", name=op.f("pk_startup_founder_requests")
        ),
    )
    op.create_table(
        "startup_founders",
        sa.Column("startup_id", sa.Text(), nullable=False),
        sa.Column("founder_id", sa.Text(), nullable=False),
        sa.Column("role", sa.String(length=150), nullable=False),
        sa.ForeignKeyConstraint(
            ["founder_id"],
            ["founders.id"],
            name=op.f("fk_startup_founders_founder_id_founders"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["startup_id"],
            ["startups.id"],
            name=op.f("fk_startup_founders_startup_id_startups"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "startup_id", "founder_id", name=op.f("pk_startup_founders")
        ),
    )
    op.create_index(
        op.f("ix_startup_founders_founder_id"),
        "startup_founders",
        ["founder_id"],
        unique=False,
    )
    op.create_table(
        "job_technologies",
        sa.Column("job_id", sa.Text(), nullable=False),
        sa.Column("position", sa.SmallInteger(), nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.CheckConstraint(
            "position BETWEEN 0 AND 39", name=op.f("ck_job_technologies_position")
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["jobs.id"],
            name=op.f("fk_job_technologies_job_id_jobs"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("job_id", "position", name=op.f("pk_job_technologies")),
    )
    op.create_table(
        "submissions",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("startup_id", sa.Text(), nullable=True),
        sa.Column("job_id", sa.Text(), nullable=True),
        sa.Column("contact_email", sa.String(length=254), nullable=False),
        sa.Column("status", sa.Text(), server_default="pending", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "(status = 'approved') = (published_at IS NOT NULL)",
            name=op.f("ck_submissions_publication"),
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'approved', 'rejected')",
            name=op.f("ck_submissions_status"),
        ),
        sa.CheckConstraint(
            "(startup_id IS NOT NULL AND job_id IS NULL AND startup_id = id) OR (job_id IS NOT NULL AND startup_id IS NULL AND job_id = id)",
            name=op.f("ck_submissions_target"),
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["jobs.id"],
            name=op.f("fk_submissions_job_id_jobs"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["startup_id"],
            ["startups.id"],
            name=op.f("fk_submissions_startup_id_startups"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_submissions")),
        sa.UniqueConstraint("job_id", name=op.f("uq_submissions_job_id")),
        sa.UniqueConstraint("startup_id", name=op.f("uq_submissions_startup_id")),
    )
    op.create_index(
        "ix_submissions_review_queue",
        "submissions",
        ["status", sa.literal_column("created_at DESC"), "id"],
        unique=False,
    )


def downgrade() -> None:
    # PostgreSQL drops a table's indexes with the table.
    op.drop_table("submissions")
    op.drop_table("job_technologies")

    op.drop_table("startup_founders")
    op.drop_table("startup_founder_requests")

    op.drop_table("jobs")
    op.drop_table("startups")

    op.drop_table("sessions")
    op.drop_table("founders")
