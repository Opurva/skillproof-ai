# Security

## Module 0 scope

No authentication exists yet (Module 1 introduces JWT auth with
refresh-token rotation). Module 0's security surface is limited to:

## Secrets management

- No secrets are committed to the repository. `.env.example` documents
  every variable name with placeholder/non-production values only.
- `.env` (the real file, with real values) is git-ignored — see
  `.gitignore`.
- `docker-compose.yml` reads all sensitive values from `.env` via
  `env_file:` / `${VAR}` interpolation — nothing is hardcoded in the
  compose file itself.

## CORS

`BACKEND_CORS_ORIGINS` is a comma-separated allow-list, parsed by
`Settings.cors_origins_list` in `app/core/config.py`. Only origins in
this list may make cross-origin requests to the API. Update this list
per-environment (development vs. staging vs. production) rather than
using a wildcard.

## Information disclosure

- `/api/v1/readiness` reports dependency status (`healthy`/`unhealthy`)
  only — never the underlying connection string, hostname, or
  credentials. Covered by
  `tests/test_health.py::test_readiness_does_not_leak_connection_string`.
- The global exception handler (`app/core/exceptions.py`) returns a
  generic `"An unexpected error occurred."` message for unhandled
  exceptions rather than the raw exception string, which could otherwise
  leak internals (file paths, query fragments, etc.). Full details are
  logged server-side (with the request ID) instead.

## Planned for later modules

- Module 1: JWT access tokens, refresh-token rotation, HttpOnly cookies
  where appropriate, Argon2/bcrypt password hashing.
- Module 3: resume file storage — access-controlled, scoped to the
  owning user, never publicly listable.
- Ongoing: user ownership enforcement on all private resources (rule
  14), input validation on all user-supplied data (rule 13).
