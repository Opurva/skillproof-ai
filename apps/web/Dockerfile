# syntax=docker/dockerfile:1

FROM node:20.16.0-slim AS base

RUN corepack enable && corepack prepare pnpm@9.11.0 --activate

WORKDIR /workspace

# --- Install dependencies at the workspace root so pnpm can link packages/* ---
COPY pnpm-workspace.yaml package.json pnpm-lock.yaml /workspace/
COPY apps/web/package.json /workspace/apps/web/package.json
COPY packages/shared-types/package.json /workspace/packages/shared-types/package.json
COPY packages/role-catalogue/package.json /workspace/packages/role-catalogue/package.json
COPY packages/project-catalogue/package.json /workspace/packages/project-catalogue/package.json

RUN pnpm install

# --- Copy source ---
COPY apps/web /workspace/apps/web
COPY packages /workspace/packages

WORKDIR /workspace/apps/web

EXPOSE 3000

HEALTHCHECK --interval=10s --timeout=5s --start-period=15s --retries=5 \
    CMD node -e "fetch('http://localhost:3000').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["pnpm", "dev", "--hostname", "0.0.0.0"]
