# Contributing

This is currently a solo-developed project, built incrementally module
by module (see `docs/architecture.md` for the full module list). These
guidelines exist so the codebase stays consistent as it grows and so any
future contributor can onboard quickly.

## Engineering rules (apply to every change)

1. Inspect the existing code before modifying it — don't rewrite a
   working module without a clear reason.
2. Preserve established API contracts and naming conventions
   (`docs/api-contracts.md` is the source of truth).
3. Keep backend layering intact: routes stay thin and delegate to
   services; ORM models stay separate from Pydantic schemas; use the
   repository pattern for data access (introduced starting Module 1).
4. Use strict TypeScript and full Python type hints — no `any` /
   untyped function signatures.
5. Every database schema change goes through an Alembic migration —
   never hand-edit the schema.
6. Never hardcode secrets, tokens, URLs, or credentials. Add every new
   environment variable to `.env.example` with a placeholder value.
7. Validate all user input at the API boundary (Pydantic schemas).
8. Enforce user ownership on private resources once auth exists
   (Module 1+).
9. Add tests for both success and failure paths on anything you change.
10. Update the relevant `docs/*.md` file in the same change that alters
    the behavior it documents.

## Commit conventions

- One logical change per commit; avoid bundling unrelated modules.
- Use imperative, present-tense subject lines (e.g. `Add readiness
  endpoint`, not `Added` or `Adding`).
- Reference the module number in the body when relevant (e.g. `Module
  0: ...`).

## Branching

- `main` is always deployable.
- Feature branches: `module-<n>-<short-topic>`.

## Before opening a PR

- [ ] `pytest` passes (backend)
- [ ] `pnpm test` passes (frontend unit)
- [ ] `pnpm lint` and `pnpm typecheck` pass
- [ ] Relevant docs updated
- [ ] No secrets or `.env` committed
