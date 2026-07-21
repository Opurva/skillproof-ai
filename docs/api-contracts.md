# API Contracts

All endpoints are versioned under the prefix configured by
`API_V1_PREFIX` (default `/api/v1`).

## GET /api/v1/health

Liveness probe. No dependency checks, no I/O.

**Response `200`:**
```json
{
  "status": "healthy",
  "service": "skillproof-api",
  "version": "0.1.0"
}
```

## GET /api/v1/readiness

Readiness probe. Checks PostgreSQL and Redis connectivity.
**Always returns HTTP 200** — inspect the `status` field, not the HTTP
status code, to determine actual readiness. Never exposes connection
strings, credentials, or hostnames.

**Response `200` (ready):**
```json
{
  "status": "ready",
  "service": "skillproof-api",
  "version": "0.1.0",
  "dependencies": [
    { "name": "postgresql", "status": "healthy" },
    { "name": "redis", "status": "healthy" }
  ]
}
```

**Response `200` (degraded — e.g. Postgres down):**
```json
{
  "status": "degraded",
  "service": "skillproof-api",
  "version": "0.1.0",
  "dependencies": [
    { "name": "postgresql", "status": "unhealthy" },
    { "name": "redis", "status": "healthy" }
  ]
}
```

## Error shape (all non-2xx responses)

Every error — validation failures, `HTTPException`s raised anywhere in
the app, and unhandled exceptions — is normalized to this shape by the
handlers in `app/core/exceptions.py`:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [
      { "field": "body.email", "message": "value is not a valid email address" }
    ]
  },
  "request_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6"
}
```

`details` is omitted (`null`) for errors without field-level detail
(e.g. a plain 404 or 500). `code` is a stable, machine-readable string —
see `_code_for_status()` in `app/core/exceptions.py` for the current
mapping (`BAD_REQUEST`, `UNAUTHORIZED`, `FORBIDDEN`, `NOT_FOUND`,
`CONFLICT`, `VALIDATION_ERROR`, `RATE_LIMITED`, `INTERNAL_SERVER_ERROR`).

## Response envelope philosophy

Successful responses are **not** wrapped in a generic envelope — an
endpoint returns its resource schema directly (`HealthResponse`,
`ReadinessResponse`, and so on in later modules). Only two things get a
dedicated envelope: **errors** (`ErrorResponse`, above) and **paginated
list endpoints** (`PaginatedResponse`, reserved in
`app/schemas/common.py` for use starting whichever module introduces the
first list endpoint). This keeps frontend service functions
(`apps/web/services/*.ts`) simple — they return the resource type
directly rather than unwrapping a `data` key on every call.

## Headers

Every response includes an `X-Request-ID` header (echoed from the
request if the client supplied one, otherwise generated server-side).
Use it to correlate a client-observed error with backend logs.
