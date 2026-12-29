# Web

See [the workspace guide](../README.md) for setup, commands, environment settings and deployment.

## Organization

- `src/app` handles routing and server rendering. Public URLs include /, /startups, /startups/[slug], /vacantes, /vacantes/[id], /guardadas, /sumar-startup and /publicar-vacante.
- `src/components` contains layouts, cards, accessible forms, states and the moderation dashboard. Fonts are bundled locally.
- `src/lib/api` handles server calls, the explicit mock adapter and the browser client. Server components call FastAPI directly. The browser calls only the same-origin allowlisted proxy under /api/v1. The proxy validates POST origins, rejects redirects from the backend and forwards only the admin session cookie to admin endpoints.
- `src/lib/validation` defines Zod input schemas and HTTPS link checks. `src/types` derives submission and entity types. `src/hooks` persists only saved job IDs under `sm:jobs:v1` in localStorage.
- `/admin/login` submits a password to FastAPI through the proxy. No password is configured or stored in the web application. The backend sets an HttpOnly admin_session cookie with Path=/, SameSite=Strict and Secure in production. Set no Domain attribute. Backend session verification is required for every admin read and decision. Requests returning 401 or 403 redirect protected pages to login. `/admin` displays counts from filtered totals. `/admin/solicitudes` accepts status and page query parameters.

## Directory contract

GET /api/v1/startups accepts q, city, category, stage, page and page_size. GET /api/v1/startups/{slug} returns one public record. GET /api/v1/sectors lists published categories. The [Zod contracts](src/lib/validation/index.ts) validate incoming listings. The profile shows a founder's role for this particular company. The form requires explicit permission for each founder and accepts optional public HTTPS links. The contact email is for moderation only.

Development defaults to the live API. Enable mock data explicitly only for offline demonstrations.
