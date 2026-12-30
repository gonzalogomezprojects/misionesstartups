"""Persist normalized directory fields."""

import unicodedata

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

# Table, primary key, individually folded fields, and optional search components.
_TABLES = (
    (
        "startups",
        ("id",),
        ("id", "name", "category", "city", "stage"),
        ("name", "description", "problem"),
    ),
    ("jobs", ("id",), ("title", "city"), ()),
    ("job_technologies", ("job_id", "position"), ("name",), ()),
)


def _fold(value: object) -> str:
    # Freeze the algorithm here so later changes to app.normalization cannot affect 0002.
    return "".join(
        c
        for c in unicodedata.normalize("NFD", str(value or "")).casefold()
        if not unicodedata.combining(c)
    )


def _folded_columns(
    fields: tuple[str, ...], search: tuple[str, ...]
) -> tuple[str, ...]:
    return tuple(f"{field}_folded" for field in fields) + (
        ("search_folded",) if search else ()
    )


def upgrade() -> None:
    connection = op.get_bind()
    for table_name, keys, fields, search in _TABLES:
        folded = _folded_columns(fields, search)
        for name in folded:
            op.add_column(
                table_name,
                sa.Column(name, sa.Text(), nullable=False, server_default=""),
            )

        sources = dict.fromkeys((*keys, *fields, *search))
        table = sa.table(table_name, *(sa.column(name) for name in (*sources, *folded)))
        rows = connection.execute(sa.select(*(table.c[name] for name in sources)))
        # Finish reading before updating the same table, including on SQLite.
        values = []
        for row in rows.mappings().all():
            params = {f"pk_{key}": row[key] for key in keys}
            params.update({f"{field}_folded": _fold(row[field]) for field in fields})
            if search:
                params["search_folded"] = _fold(
                    " ".join(row[name] or "" for name in search)
                )
            values.append(params)
        if values:
            statement = table.update().where(
                *(table.c[key] == sa.bindparam(f"pk_{key}") for key in keys)
            )
            connection.execute(
                statement.values({name: sa.bindparam(name) for name in folded}), values
            )

        # Match the ORM metadata on PostgreSQL. On SQLite keep the default to
        # avoid rebuilding FK-linked tables just to drop it.
        if connection.dialect.name == "postgresql":
            for name in folded:
                op.alter_column(table_name, name, server_default=None)


def downgrade() -> None:
    for table_name, _keys, fields, search in reversed(_TABLES):
        for name in reversed(_folded_columns(fields, search)):
            op.drop_column(table_name, name)
