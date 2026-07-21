# Development Guide

## Prerequisites

- Docker Desktop (or Docker Engine + Compose v2)
- Node.js >= 20.11 and pnpm >= 9 (only needed for running the frontend
  outside Docker)
- Python 3.11 and Poetry >= 1.8 (only needed for running the backend
  outside Docker)

## Local setup

1. Copy the environment template:
   ```
   cp .env.example .env
   ```
2. Start everything:
   ```
   docker compose up --build
   ```
3. Visit:
   - Frontend: http://localhost:3000
   - Frontend health dashboard: http://localhost:3000/health
   - Backend health: http://localhost:8000/api/v1/health
   - Backend readiness: http://localhost:8000/api/v1/readiness
   - Backend interactive docs: http://localhost:8000/docs

See the root `README.md` for the full command reference (Windows
PowerShell, Docker, non-Docker, migrations, tests, linting).

## Migration guide

See `docs/database.md`. In short: modify/add a SQLAlchemy model, run
`alembic revision --autogenerate -m "<message>"` from `apps/api/`,
inspect the generated file, then `alembic upgrade head`.

## Testing guide

- Backend: `pytest` (from `apps/api/`, inside the Poetry environment or
  the `api` container). Covers success paths (healthy dependencies) and
  failure/degraded paths (Postgres or Redis down) for the readiness
  endpoint, plus a check that no connection string ever leaks into a
  response body.
- Frontend unit tests: `pnpm test` (Vitest + React Testing Library) —
  covers the `HealthStatusCard` component's healthy/unhealthy/detail
  rendering.
- Frontend e2e tests: `pnpm test:e2e` (Playwright) — requires the app to
  be running (Docker Compose or `pnpm dev`) at `http://localhost:3000`.
  `scripts/wait-for-services.sh` can be used to block until both the API
  and web app respond before running these.

## Environment-variable reference

See `.env.example` at the repo root — every variable used by any service
is declared there with a description-bearing comment and a
non-production placeholder value.

## Git workflow

- `main` is the always-deployable branch.
- Work on short-lived feature branches named `module-<n>-<short-topic>`,
  e.g. `module-1-auth-onboarding`.
- One module = one (or a small number of) focused commit(s); avoid mixing
  unrelated modules in a single commit.
- Open a PR into `main` per module; CI (GitHub Actions, added starting
  Module 14) must pass before merge.

## Contribution guidelines

See `CONTRIBUTING.md`.

## Troubleshooting

**`docker compose up` fails with a port conflict (3000/8000/5432/6379
already in use)**
Stop whatever is bound to that port locally, or change the left-hand
side of the port mapping in `docker-compose.yml` (e.g. `"3001:3000"`).

**`api` container keeps restarting / unhealthy**
Run `docker compose logs api` — most commonly this is a missing/invalid
`DATABASE_URL` in `.env`, or Postgres not yet accepting connections
(the `depends_on: condition: service_healthy` should prevent this, but
check `docker compose ps` to confirm `postgres` shows `healthy`).

**`celery_worker` container keeps restarting**
Run `docker compose logs celery_worker`. Usually a Redis connectivity
issue — confirm `redis` shows `healthy` in `docker compose ps` and that
`CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` in `.env` point at the
`redis` service hostname (not `localhost`) when running inside Docker.

**Frontend can't reach the backend (`NEXT_PUBLIC_API_BASE_URL`)**
When running the frontend via Docker Compose against the Dockerized API,
`NEXT_PUBLIC_API_BASE_URL` should be `http://localhost:8000` if the
browser (not the container) is making the request — browser-side
`fetch` calls resolve against the host machine's `localhost`, not the
Docker network, since `NEXT_PUBLIC_*` vars are baked into the client
bundle.

**`alembic upgrade head` says "No such revision" or similar**
The `alembic/versions/` directory is intentionally empty in Module 0 —
there is nothing to upgrade to yet. This is expected; the command will
effectively no-op until the first migration is added in Module 1.

**Poetry install fails building `asyncpg` inside Docker**
Confirm the base image still has `build-essential` and `libpq-dev`
installed (see `apps/api/Dockerfile`) — these provide the headers
`asyncpg`'s C extension needs to compile.
