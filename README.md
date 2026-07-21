# SkillProof AI

Evidence-based learning, portfolio, and interview intelligence platform.
SkillProof AI compares skills a user *claims* (resume, self-reported)
against skills *supported by evidence* (GitHub activity, assessments,
completed projects, interview performance), identifies gaps against a
selected career role, and generates a personalized learning roadmap,
project recommendations, and a career-readiness score.

This is a full-scale product built incrementally, module by module. See
`docs/architecture.md` for the system design and `docs/` generally for
deeper documentation on each subsystem.

## Current status

**Module 0 — Project Foundation & Architecture** is implemented:
monorepo structure, Next.js frontend, FastAPI backend, PostgreSQL,
Redis, a Celery worker foundation, Docker Compose orchestration, health
and readiness checks, and testing/linting/type-checking scaffolding.
No authentication or product-intelligence features exist yet.

## Monorepo layout

```
apps/web            Next.js App Router frontend
apps/api             FastAPI backend
packages/            Shared TypeScript packages (empty until later modules)
infrastructure/       Docker + deployment configuration
docs/                Architecture, database, API contract, security docs
scripts/             Developer convenience scripts
```

## Quick start (Docker)

```
cp .env.example .env
docker compose up --build
```

Then visit:
- Frontend: http://localhost:3000
- Health dashboard: http://localhost:3000/health
- Backend health: http://localhost:8000/api/v1/health
- Backend readiness: http://localhost:8000/api/v1/readiness
- Backend interactive docs (Swagger UI): http://localhost:8000/docs

For the full command reference — Windows PowerShell setup, running
without Docker, migrations, tests, linting, type-checking, and
Playwright — see the setup instructions provided with each module, and
`docs/development-guide.md` for the durable reference copy.

## Documentation

- [`docs/architecture.md`](docs/architecture.md) — system design and layering
- [`docs/database.md`](docs/database.md) — database and migration approach
- [`docs/api-contracts.md`](docs/api-contracts.md) — endpoint contracts and error shape
- [`docs/scoring.md`](docs/scoring.md) — skill/readiness scoring (reserved for later modules)
- [`docs/security.md`](docs/security.md) — security posture
- [`docs/development-guide.md`](docs/development-guide.md) — setup, testing, troubleshooting

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md).
