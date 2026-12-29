import hmac
import re
import secrets
import time
import uuid
from datetime import UTC, datetime

from .repositories import fold

TTL = 8 * 3600


class DomainError(Exception):
    def __init__(self, status, detail):
        self.status = status
        self.detail = detail


class PlatformService:
    def __init__(self, repo, password):
        self.repo = repo
        self.password = password

    def digest(self, token):
        return hmac.digest(self.password.encode(), token.encode(), "sha256").hex()

    def login(self, password):
        if len(self.password) < 16:
            raise DomainError(503, "Admin access is disabled")
        if not secrets.compare_digest(password.encode(), self.password.encode()):
            raise DomainError(401, "Invalid credentials")
        token = secrets.token_urlsafe(32)
        self.repo.session_create(self.digest(token), int(time.time()) + TTL)
        return token

    def authorize(self, token):
        key = self.digest(token)
        if len(self.password) < 16 or not self.repo.session_valid(key):
            raise DomainError(401, "Login required")
        return key

    def submit(self, body):
        if body.type == "job":
            company = self.repo.get(body.payload.startup_id)
            if (
                not company
                or company["type"] != "startup"
                or company["status"] != "approved"
            ):
                raise DomainError(404, "Unknown startup")
        uid = uuid.uuid4().hex
        self.repo.add(
            uid,
            body.type,
            str(body.contact_email),
            body.payload.model_dump(mode="json", exclude_none=True),
        )
        return {"id": uid, "status": "pending"}

    def decide(self, uid, status):
        item = self.repo.get(uid, lock=True)
        if not item:
            raise DomainError(404, "Resource not found")
        if item["status"] != "pending":
            raise DomainError(409, "Already reviewed")
        slug = published = None
        if status == "approved":
            published = datetime.now(UTC).isoformat()
            if item["type"] == "startup":
                base = (
                    re.sub("[^a-z0-9]+", "-", fold(item["payload"]["name"])).strip("-")[
                        :110
                    ]
                    or "startup"
                )
                slug = f"{base}-{uid}"
                for founder in item["payload"].get("founders", []):
                    if founder.get("authorized") is True:
                        self.repo.link_founder(uid, uuid.uuid4().hex, founder)
        self.repo.decide(uid, status, slug, published)
        return {"id": uid, "status": status}

    def public(self, kind, filters):
        startups = self.repo.rows("startup", "approved")
        companies = {s["id"]: s for s in startups}
        jobs = self.repo.rows("job", "approved")
        from collections import Counter

        teams = self.repo.teams() if kind == "startup" else {}
        counts = Counter(j["payload"]["startup_id"] for j in jobs)
        items = []
        for row in startups if kind == "startup" else jobs:
            payload = row["payload"]
            if kind == "startup":
                item = {
                    **payload,
                    "id": row["id"],
                    "slug": row["slug"],
                    "active_jobs": counts[row["id"]],
                    "founders": teams.get(row["id"], []),
                }
            else:
                company = companies.get(payload["startup_id"])
                if not company:
                    continue
                item = {
                    **payload,
                    "id": row["id"],
                    "published_at": row["published_at"],
                    "startup_name": company["payload"]["name"],
                    "startup_slug": company["slug"],
                }
            if any(
                fold(item.get(k)) != fold(v)
                for k, v in filters.items()
                if v and k != "q"
            ):
                continue
            q = fold(filters.get("q", "")).strip()
            searchable = (
                " ".join(
                    item.get(field) or ""
                    for field in ("name", "description", "problem")
                )
                if kind == "startup"
                else " ".join(
                    [item["title"], item["startup_name"], *item["technologies"]]
                )
            )
            if q and q not in fold(searchable):
                continue
            items.append(item)
        if kind == "startup":
            items.sort(key=lambda item: fold(item["name"]))
        else:
            items.sort(key=lambda item: item["published_at"], reverse=True)
        return items

    def detail(self, kind, key):
        field = "slug" if kind == "startup" else "id"
        for item in self.public(kind, {}):
            if item[field] == key:
                return item
        raise DomainError(404, "Resource not found")


def paginate(items, page, size):
    return {
        "items": items[(page - 1) * size : page * size],
        "total": len(items),
        "page": page,
        "page_size": size,
    }
