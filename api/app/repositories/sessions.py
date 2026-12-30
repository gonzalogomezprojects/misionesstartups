from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import AdminSession


class SessionRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, digest: str, expires_at: datetime, *, now: datetime) -> None:
        self.session.execute(delete(AdminSession).where(AdminSession.expires_at <= now))
        self.session.add(AdminSession(digest=digest, expires_at=expires_at))

    def is_valid(self, digest: str, *, now: datetime) -> bool:
        return (
            self.session.scalar(
                select(AdminSession.digest).where(
                    AdminSession.digest == digest, AdminSession.expires_at > now
                )
            )
            is not None
        )

    def delete(self, digest: str) -> None:
        self.session.execute(delete(AdminSession).where(AdminSession.digest == digest))
