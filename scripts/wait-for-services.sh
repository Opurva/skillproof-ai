#!/usr/bin/env bash
# Waits for the API and web services to report healthy before proceeding.
# Useful before running Playwright e2e tests against Docker Compose services.
#
# Usage: ./scripts/wait-for-services.sh

set -euo pipefail

API_URL="${NEXT_PUBLIC_API_BASE_URL:-http://localhost:8000}"
WEB_URL="${PLAYWRIGHT_BASE_URL:-http://localhost:3000}"
MAX_ATTEMPTS=30
SLEEP_SECONDS=2

wait_for() {
  local name="$1"
  local url="$2"
  local attempt=1

  echo "Waiting for ${name} at ${url} ..."
  while [ "$attempt" -le "$MAX_ATTEMPTS" ]; do
    if curl -sf "$url" > /dev/null 2>&1; then
      echo "${name} is up."
      return 0
    fi
    attempt=$((attempt + 1))
    sleep "$SLEEP_SECONDS"
  done

  echo "Timed out waiting for ${name} at ${url}" >&2
  return 1
}

wait_for "API" "${API_URL}/api/v1/health"
wait_for "Web" "${WEB_URL}"

echo "All services are up."
