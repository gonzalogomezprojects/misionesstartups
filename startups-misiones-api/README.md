# Startups Misiones API

FastAPI monolith with PostgreSQL. One application owns public listings,
submission moderation and administrator sessions.

## Layers

- `app/main.py` handles HTTP, dependency injection and cookies.
- `app/models.py` validates request data with Pydantic.
- `app/services.py` implements business rules and authorization.
- `app/repositories.py` owns SQL, connections and transactions. PostgreSQL
  locks reviewed rows during decisions. SQLite is supported for isolated tests.

## Development

See [the workspace guide](../README.md) for local Docker and Python setup, PostgreSQL integration tests, seed and deployment.

## Directory

Startup submissions require name, description, category (sector), city (locality) and a private contact email. All other profile fields are optional. Public responses include generated id, slug, active_jobs and founders. Website uses the existing website key. Public founder profiles require full_name, role and explicit authorization in the submission. Moderators must verify permission before approval. Shared profiles are linked by stable IDs in startup_founders. Submissions create new identities to avoid linking unrelated people with matching names. Reuse an existing identity only through a trusted repository operation after verification. No automatic name matching.

## API

All routes use /api/v1. Lists accept page and page_size (1–100).

- GET /health
- GET /startups and /startups/{slug} — q, category, city, stage
- GET /sectors
- GET /jobs and /jobs/{id} — q, city, mode, level, startup_id
- POST /submissions — type, contact_email and payload
- POST /admin/login — password, sets an HttpOnly session cookie
- POST /admin/logout — revokes the session
- GET /admin/submissions — authenticated, optional status filter
- POST /admin/submissions/{id}/approve or /reject — authenticated

Only approved submissions are public. Session tokens are stored as keyed
digests. Changing the admin password invalidates existing sessions.

For production use HTTPS, secure cookies, managed secrets, database backups,
migrations and ingress rate limits. Schema creation currently runs at startup;
introduce versioned migrations before changing deployed schemas.
