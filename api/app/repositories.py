"""Persistence boundary. PostgreSQL is the default, SQLite is for isolated tests."""

import json
import sqlite3
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


def fold(value):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", str(value or "")).casefold()
        if not unicodedata.combining(c)
    )


class Database:
    def __init__(self, url):
        self.url = url
        self.sqlite = url.startswith("sqlite:///")

    @contextmanager
    def transaction(self):
        if self.sqlite:
            Path(self.url.removeprefix("sqlite:///")).parent.mkdir(
                parents=True, exist_ok=True
            )
            connection = sqlite3.connect(
                self.url.removeprefix("sqlite:///"), timeout=15
            )
            connection.row_factory = sqlite3.Row
        else:
            connection = psycopg.connect(self.url, row_factory=dict_row)
        try:
            if self.sqlite:
                connection.execute("BEGIN IMMEDIATE")
            yield Repository(connection, self.sqlite)
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self):
        with self.transaction() as repo:
            repo.execute("""CREATE TABLE IF NOT EXISTS submissions (
                id TEXT PRIMARY KEY, type TEXT NOT NULL, contact_email TEXT NOT NULL,
                payload TEXT NOT NULL, status TEXT NOT NULL, slug TEXT UNIQUE,
                published_at TEXT, created_at DOUBLE PRECISION NOT NULL)""")
            repo.execute(
                "CREATE INDEX IF NOT EXISTS submission_status ON submissions(status,type)"
            )
            repo.execute("""CREATE TABLE IF NOT EXISTS sessions (
                digest TEXT PRIMARY KEY, expires BIGINT NOT NULL)""")

            repo.execute("""CREATE TABLE IF NOT EXISTS founders (
                id TEXT PRIMARY KEY, profile TEXT NOT NULL)""")
            repo.execute("""CREATE TABLE IF NOT EXISTS startup_founders (
                startup_id TEXT REFERENCES submissions(id) ON DELETE CASCADE,
                founder_id TEXT REFERENCES founders(id), role TEXT NOT NULL,
                PRIMARY KEY(startup_id,founder_id))""")


class Repository:
    def link_founder(self, startup_id, founder_id, person):
        profile = {k: v for k, v in person.items() if k not in {"authorized", "role"}}
        self.execute(
            "INSERT INTO founders(id,profile) VALUES(?,?) ON CONFLICT(id) DO NOTHING",
            (founder_id, json.dumps(profile)),
        )
        self.execute(
            """INSERT INTO startup_founders(startup_id,founder_id,role)
             VALUES(?,?,?) ON CONFLICT(startup_id,founder_id) DO NOTHING""",
            (startup_id, founder_id, person["role"]),
        )

    def teams(self):
        teams = {}
        for row in self.execute("""SELECT sf.startup_id,f.id,f.profile,sf.role
          FROM startup_founders sf JOIN founders f ON f.id=sf.founder_id ORDER BY f.id""").fetchall():
            teams.setdefault(row["startup_id"], []).append(
                {**json.loads(row["profile"]), "id": row["id"], "role": row["role"]}
            )
        return teams

    def __init__(self, connection, sqlite):
        self.connection = connection
        self.sqlite = sqlite

    def execute(self, sql, args=()):
        if not self.sqlite:
            sql = sql.replace("?", "%s")
        return self.connection.execute(sql, args)

    def get(self, uid, lock=False):
        suffix = " FOR UPDATE" if lock and not self.sqlite else ""
        row = self.execute(
            "SELECT * FROM submissions WHERE id=?" + suffix, (uid,)
        ).fetchone()
        return self.decode(row) if row else None

    @staticmethod
    def decode(row):
        item = dict(row)
        item["payload"] = json.loads(item["payload"])
        return item

    def add(self, uid, kind, email, payload):
        self.execute(
            """INSERT INTO submissions
            (id,type,contact_email,payload,status,created_at) VALUES(?,?,?,?,?,?)""",
            (uid, kind, email, json.dumps(payload), "pending", time.time()),
        )

    def decide(self, uid, status, slug, published):
        self.execute(
            "UPDATE submissions SET status=?,slug=?,published_at=? WHERE id=?",
            (status, slug, published, uid),
        )

    def rows(self, kind=None, status=None):
        clauses, args = [], []
        for column, value in (("type", kind), ("status", status)):
            if value:
                clauses.append(column + "=?")
                args.append(value)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        return [
            self.decode(row)
            for row in self.execute(
                "SELECT * FROM submissions" + where + " ORDER BY created_at DESC,id",
                args,
            ).fetchall()
        ]

    def session_create(self, digest, expires):
        self.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))
        self.execute(
            "INSERT INTO sessions(digest,expires) VALUES(?,?)", (digest, expires)
        )

    def session_valid(self, digest):
        return bool(
            self.execute(
                "SELECT 1 FROM sessions WHERE digest=? AND expires>?",
                (digest, time.time()),
            ).fetchone()
        )

    def session_delete(self, digest):
        self.execute("DELETE FROM sessions WHERE digest=?", (digest,))
