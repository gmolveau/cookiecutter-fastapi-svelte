FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim@sha256:82f018bb3bd8b1d12c376c3e87da186ec1932cbf91bc8e73089feea6428fec00 AS base

SHELL ["/bin/bash", "-c"]

COPY --from=ghcr.io/casey/just:latest@sha256:60c0e2abbf221ee0a8ea9a5057160a30a4a7f1c1603bd3bf35c8aea01401d357 /just /usr/local/bin/

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

FROM base AS dev

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=justfile,target=justfile \
    just install-dev

COPY . /app

RUN --mount=type=cache,target=/root/.cache/uv \
    just install-dev

EXPOSE 8000

CMD ["just", "run-dev"]

FROM node:trixie-slim@sha256:46c2e03fa9f715d1568ebf054e27d2cf74d4c0897f2ad1763ae571d27190dfdd AS frontend-build

SHELL ["/bin/bash", "-c"]

COPY --from=ghcr.io/casey/just:latest@sha256:60c0e2abbf221ee0a8ea9a5057160a30a4a7f1c1603bd3bf35c8aea01401d357 /just /usr/local/bin/

RUN npm install -g pnpm@12.9.1

# The frontend package pins pnpm via devEngines; self-management breaks under
# the native pnpm 12 binaries, so pin the image tool and disable the switcher.
ENV npm_config_manage_package_manager_versions=false

ENV PNPM_HOME="/pnpm"
ENV PATH="$PNPM_HOME:$PATH"

WORKDIR /app

# frontend-src is a named build context pointing at ./frontend (see CI workflow)
COPY --from=frontend-src package.json pnpm-lock.yaml pnpm-workspace.yaml justfile ./

RUN --mount=type=cache,id=pnpm,target=/pnpm/store just install-dev

COPY --from=frontend-src . .

RUN --mount=type=cache,id=pnpm,target=/pnpm/store just build

FROM base AS prod

ARG APP_VERSION
ENV APP_VERSION=$APP_VERSION

ENV FRONTEND_DIST=/app/frontend_dist

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=justfile,target=justfile \
    just install

COPY . /app

RUN --mount=type=cache,target=/root/.cache/uv \
    just install

COPY --from=frontend-build /app/build /app/frontend_dist

EXPOSE 8000

CMD ["just", "run-prod"]
