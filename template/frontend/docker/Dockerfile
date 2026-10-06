FROM node:trixie-slim@sha256:46c2e03fa9f715d1568ebf054e27d2cf74d4c0897f2ad1763ae571d27190dfdd AS base

SHELL ["/bin/bash", "-c"]

FROM base AS dev_base

COPY --from=ghcr.io/casey/just:latest@sha256:60c0e2abbf221ee0a8ea9a5057160a30a4a7f1c1603bd3bf35c8aea01401d357 /just /usr/local/bin/

RUN npm install -g pnpm@12.9.1

# The frontend package pins pnpm via devEngines; self-management breaks under
# the native pnpm 12 binaries, so pin the image tool and disable the switcher.
ENV npm_config_manage_package_manager_versions=false

ENV PNPM_HOME="/pnpm"
ENV PATH="$PNPM_HOME:$PATH"

COPY . /app
WORKDIR /app

FROM dev_base AS dev
RUN --mount=type=cache,id=pnpm,target=/pnpm/store just install-dev
EXPOSE 5173
CMD [ "just", "run-dev" ]
