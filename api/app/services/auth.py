import hmac
import secrets
from datetime import UTC, datetime, timedelta

from app.repositories.sessions import SessionRepository

from .common import DomainError

TTL = 8 * 3600


class AuthService:
    def __init__(self, repo: SessionRepository, password: str):
        self.repo = repo
        self.password = password

    def _digest(self, token: str) -> str:
        return hmac.digest(self.password.encode(), token.encode(), "sha256").hex()

    def login(self, password: str) -> str:
        if len(self.password) < 16:
            raise DomainError(503, "Admin access is disabled")
        if not secrets.compare_digest(password.encode(), self.password.encode()):
            raise DomainError(401, "Invalid credentials")
        token = secrets.token_urlsafe(32)
        now = datetime.now(UTC)
        expires_at = now.replace(microsecond=0) + timedelta(seconds=TTL)
        self.repo.create(self._digest(token), expires_at, now=now)
        return token

    def authorize(self, token: str) -> str:
        key = self._digest(token)
        if len(self.password) < 16 or not self.repo.is_valid(
            key, now=datetime.now(UTC)
        ):
            raise DomainError(401, "Login required")
        return key

    def logout(self, key: str) -> None:
        self.repo.delete(key)
