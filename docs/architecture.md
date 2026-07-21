# Architecture

## Overview

SkillProof AI is a monorepo containing a Next.js frontend (`apps/web`), a
FastAPI backend (`apps/api`), and shared TypeScript packages
(`packages/*`). Module 0 establishes the project skeleton, orchestration,
and health/readiness observability that every later module builds on.

## Backend layering

The backend enforces strict separation of concerns:

```
API routes (app/api/v1/endpoints)
  -> Pydantic schemas (app/schemas)
  -> Business services (app/services)
  -> Repositories (app/repositories)       [populated starting Module 1]
  -> SQLAlchemy models (app/models)        [populated starting Module 1]
  -> Database session (app/db)
```

Routes never contain business logic — they parse the request (via
Pydantic), call a service function, and return its result. This is
demonstrated in Module 0 by `app/api/v1/endpoints/health.py`, which is a
one-line pass-through to `app/services/health_service.py`.

External integrations (`app/integrations`), AI orchestration (`app/ai`),
and ML utilities (`app/ml`) are similarly isolated from the route layer
and will be populated starting with Module 3 (Resume Intelligence) and
Module 4 (GitHub Intelligence).

## Request lifecycle

1. `RequestIDMiddleware` assigns/propagates a request ID and times the
   request.
2. CORS middleware validates the request's origin against
   `BACKEND_CORS_ORIGINS`.
3. The route handler validates input via Pydantic and delegates to a
   service.
4. Any exception is caught by a registered handler in
   `app/core/exceptions.py` and normalized into the standard
   `ErrorResponse` shape, with the request ID attached.

## Health vs. readiness

- `/api/v1/health` — liveness only. No I/O. Confirms the process itself
  is running. Used by the Docker healthcheck.
- `/api/v1/readiness` — checks PostgreSQL and Redis connectivity.
  Always returns HTTP 200; callers inspect the `status` field
  (`ready`/`degraded`) and the per-dependency `dependencies` list. This
  endpoint intentionally never raises — see `app/services/health_service.py`.

## Background processing

Celery is configured in `app/tasks/celery_app.py` with Redis as both
broker and result backend. Module 0 ships a single no-op `ping` task
purely to prove the worker boots, registers tasks, and can execute one
end-to-end. Real background jobs (resume parsing, GitHub sync, interview
scoring) are added in later modules under `app/tasks/`.

## Frontend architecture

- `app/` — Next.js App Router routes and layouts.
- `features/<feature>/` — feature-scoped hooks and components (e.g.
  `features/health/`).
- `services/` — one file per backend domain, wrapping `lib/api-client.ts`.
  Components never call `fetch` directly.
- `lib/` — cross-cutting utilities: env validation (`env.ts`), the shared
  fetch wrapper (`api-client.ts`), the TanStack Query client factory
  (`query-client.ts`), and the shadcn `cn()` helper (`utils.ts`).

## Monorepo package boundaries

`packages/shared-types`, `packages/role-catalogue`, and
`packages/project-catalogue` are pnpm workspace packages consumed by
`apps/web` via the `@skillproof/*` import alias (see
`apps/web/tsconfig.json` paths and `next.config.mjs`
`transpilePackages`). They are intentionally empty in Module 0 and will
be populated starting with Module 2 (role/skill catalogue) and Module 7
(project catalogue).

## Why these specific choices

| Area | Choice | Why |
|---|---|---|
| Backend package manager | Poetry | Deterministic dependency resolution, clean separation of dev/prod deps |
| Frontend package manager | pnpm workspaces | Efficient linking of `packages/*` without publishing to a registry |
| DB driver | asyncpg (async SQLAlchemy 2.x) | Matches FastAPI's async-first model; avoids blocking the event loop |
| Logging | stdlib JSON formatter | Structured logs without adding a dependency (e.g. structlog) before it's needed |
| Response envelope | Unwrapped success responses, wrapped errors only | Keeps frontend consumption simple; errors get a consistent, parseable shape |
