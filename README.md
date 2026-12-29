# Startups Misiones

A single Git repository and pnpm workspace for a Next.js portal and a layered FastAPI application. PostgreSQL stores listings, people, roles and moderation sessions. Python packages remain isolated in a virtual environment or container.

## Run the workshop locally

Install Git, Docker Desktop with Linux containers, Node.js 22.23 or newer in the 22.x series and pnpm 11.20.0. Clone the repository URL provided by the instructor and open the root in a terminal. The Docker path builds dependencies inside containers.

1. Copy [the template](startups-misiones-web/.env.docker.example) to `startups-misiones-web/.env.docker`. Existing installations should keep their current file. Generate two different values with the following command, one per invocation. Paste only the generated strings into the corresponding variables. Keep the file private.
   
   ```sh
   node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"
   ```

2. Start the three services and load the fictional workshop data.

   ```sh
   pnpm run up
   pnpm run seed
   ```

3. Open [the directory](http://localhost:3000/startups), [the API docs](http://localhost:8000/docs) and [the published profiles](http://localhost:8000/api/v1/startups). Search for **stock**, select **Semilla** and open Selva Digital. Compare its two team members with Yerba Data, where a shared founder holds another role. Search for **comercios** to test descriptions and **Software** using the sector filter. Test a missing name for the empty state. Website links on seed records are illustrative.
4. Use [admin](http://localhost:3000/admin/login) with the local ADMIN_PASSWORD to moderate optional submissions. Only approved records are public.
5. Run `pnpm run logs` for service logs. Stop with `pnpm run down`. The named PostgreSQL volume survives. This workspace retains the previous Compose project name and volume. A password change in the file alone does not rotate an existing database password. Never delete a volume to troubleshoot login.

The seed runs only in local Compose. It keeps existing fictional IDs, fills missing demo fields and adds examples once. Never point the demo environment at production. For an empty database expect six fictional startups and six jobs. Older installations may contain pending records and other submissions. Existing teams without public founder records appear with a privacy-friendly empty state.

## Local source development and checks

Run `pnpm install --frozen-lockfile`. With Python 3.12 available as python, run:

```sh
python -m venv startups-misiones-api/.venv
pnpm --filter startups-misiones-api run setup
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

For hot reload, stop the Compose stack, prepare a separate local PostgreSQL database, copy the [API example](startups-misiones-api/.env.example) to `startups-misiones-api/.env`, set DATABASE_URL and a private ADMIN_PASSWORD. Run `pnpm dev`. The Compose database stays private to its network. The web uses http://127.0.0.1:8000 by default in development. To change it, copy the [web example](startups-misiones-web/.env.example) to `startups-misiones-web/.env.local`. USE_MOCK_DATA=true explicitly enables an offline preview and simulated forms. Keep it false during integration. A failed backend request surfaces an error.

CI runs on pushes and pull requests. It checks lint, Python formatting, types, UI tests, API tests, an isolated PostgreSQL schema, the Next.js build and the API image. Set TEST_POSTGRES_URL to a disposable database with schema creation privileges to include PostgreSQL locally. SQLite tests run without that variable. The [workflow](.github/workflows/ci.yml) contains a test-only database password.

## Two-hour workshop

| Minutes | Exercise |
| --- | --- |
| 0–15 | Clone, inspect the Git history, create a branch and configure local variables |
| 15–35 | Build with Compose, inspect health, run the seed twice and confirm counts |
| 35–60 | Trace the browser request through Next.js, API routes, service and repository |
| 60–80 | Search, filter, inspect founders, try the empty state and compare JSON to the UI |
| 80–100 | Make a small change, run tests, commit and review the CI checks |
| 100–120 | Demonstrate the deployment settings and verify a prepared preview |

Pre-pull images, install tools and prepare provider accounts and a demo preview before class. Real deployment is a facilitator exercise. Jobs, submission and moderation are optional extensions.

## Deployment guide

1. In Railway create a project and PostgreSQL service. Add the repository as a service with root directory `/startups-misiones-api` and use its Dockerfile. Reference the PostgreSQL service DATABASE_URL in the API service. Set a private ADMIN_PASSWORD of at least 16 characters and COOKIE_SECURE=true. Leave ALLOW_DEMO_SEED unset. The image binds to PORT, defaulting to 8000. Configure `/api/v1/health` as the readiness path. Generate an HTTPS domain and check health and OpenAPI. Keep the database private.
2. In Vercel import the same repository. Set Root Directory to `startups-misiones-web`, allow files outside that directory for the workspace lockfile, select Next.js and Node.js 22.x, and use pnpm with the pinned package manager. Set server-only API_BASE_URL to the API HTTPS origin without an API path, USE_MOCK_DATA=false. Configure previews independently. Redeploy on environment changes.
3. Check health via the web proxy, public directory, a published slug, a missing slug and administrator access. The browser uses the same-origin proxy. Server-side calls use API_BASE_URL directly. Cross-origin browser access to the API is deliberately unnecessary. Preserve host and scheme at reverse proxies.
4. Require passing checks before promoting changes. Configure provider Git integration for preview builds and production branch delivery. Keep a previous deployment available for rollback and back up PostgreSQL before schema changes. Current startup DDL is additive. Existing payloads remain readable. Future destructive migrations require a separately reviewed migration and restoration plan.

[Web contract](startups-misiones-web/README.md) · [API architecture](startups-misiones-api/README.md)
