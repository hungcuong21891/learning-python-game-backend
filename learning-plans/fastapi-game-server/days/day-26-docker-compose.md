# Day 26 — Dockerize the Stack with docker-compose

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 25 — Configuration and Secrets](./day-25-config-secrets.md) · Next: [Day 27 — Connection Pooling, DB Tuning, Capacity Math](./day-27-pooling-capacity.md)

**Phase:** 4 — Production Hardening

**Measurable goal:** `docker compose up` brings up app, PG, Redis. The app inside Docker connects to PG and Redis via service names, applies migrations on startup, serves traffic on port 8000.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Multi-Stage Dockerfile for Python Apps

A Docker image is built in *layers*: each instruction in a `Dockerfile` produces a new filesystem layer. The naive single-stage approach for Python apps installs build tools (`gcc`, headers, `pip`'s wheel cache, sometimes `git`) into the same image you ship. The result is a 1+ GB image full of stuff your running app does not need — slow to push, slow to pull, larger attack surface.

A **multi-stage build** uses two (or more) `FROM` blocks in one Dockerfile. The first stage ("builder") installs everything required to *compile* dependencies. The second stage ("runtime") starts from a smaller base image and *copies only the finished artifacts* from the builder stage. Build tools never reach the final image.

```dockerfile
# Stage 1: builder
FROM python:3.12-slim AS builder
WORKDIR /app
RUN pip install --upgrade pip
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt

# Stage 2: runtime
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY app/ ./app/
COPY alembic/ ./alembic/
COPY alembic.ini .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Coming from .NET, think of the builder stage as `dotnet publish` and the runtime stage as the published output running on the smallest possible base. You ship the output, not the SDK.

The one practical fact for today: `COPY --from=builder` is what makes the build "multi-stage". The final image is dramatically smaller because the build tools never make it across.

*Reference: <https://docs.docker.com/develop/develop-images/multistage-build/>*

### `docker-compose.yml` Structure

`docker compose` orchestrates multiple containers as one logical app. The file describes *services* (containers), *networks* (how they talk), and *volumes* (how data survives). For our backend that means three services: `api` (FastAPI), `db` (Postgres), `cache` (Redis), and named volumes so DB and Redis data persist across restarts.

```yaml
services:
  api:
    build: .
    ports: ["8000:8000"]
    env_file: .env
    depends_on:
      db: { condition: service_healthy }
      cache: { condition: service_healthy }
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: app
      POSTGRES_DB: game
    volumes: ["pgdata:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
  cache:
    image: redis:7
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]

volumes:
  pgdata:
```

Key behaviour: compose creates a default bridge network where each service is reachable by its service name. From inside the `api` container, `db` resolves to the Postgres container's IP — so your DSN becomes `postgresql+asyncpg://app:app@db:5432/game`, not `localhost`. Forget this and you will spend an hour debugging "connection refused" because `localhost` inside a container means the *container itself*, not the host.

The one practical fact for today: services talk to each other by service name; named volumes (not bind mounts) keep DB data through `docker compose down`.

*Reference: <https://docs.docker.com/compose/compose-file/>*

### Migration on Entrypoint vs Init Container

Schema migrations need to run *before* the app accepts traffic. There are two common patterns and a third antipattern.

**Pattern A — Entrypoint script (simplest, what we use).** The image's entrypoint runs `alembic upgrade head` then `exec uvicorn ...`. Every time the container starts, migrations are applied (they are idempotent — already-applied ones are skipped). Pros: zero extra moving parts. Cons: if you scale to N replicas, all N race to migrate. Fine for one VM, not fine for Kubernetes.

```bash
#!/bin/sh
# entrypoint.sh
set -e
alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
```

**Pattern B — Init container / one-shot job.** A separate, short-lived container runs migrations once, exits, and only then does the app container start. In compose this is a separate service with `restart: "no"` that the api `depends_on`. In Kubernetes it is a literal `initContainer`. Pros: race-free, scales cleanly. Cons: more YAML.

**Antipattern — migrating from your laptop after deploy.** Don't. The artifact that runs in prod must contain everything needed to bring itself up. Manual steps drift.

The one practical fact for today: for a single-VM compose deploy, run `alembic upgrade head` in the entrypoint of the api container; revisit only when you scale to multiple replicas.

*Reference: <https://alembic.sqlalchemy.org/en/latest/tutorial.html#running-our-second-migration>*

### `.dockerignore`

`.dockerignore` is to `docker build` what `.gitignore` is to `git`: it excludes files from the *build context* — the bundle of files Docker sends to the daemon before any `COPY` runs. Without it, your `COPY . .` copies your `.venv` (hundreds of MB), your `.git` history, your `node_modules`, your `tests/`, possibly your `.env` (catastrophic — secret in image layer forever).

```
# .dockerignore
.venv/
__pycache__/
*.pyc
.git/
.gitignore
.env
.env.*
tests/
notes/
*.md
.pytest_cache/
.mypy_cache/
docker-compose.yml
Dockerfile
```

Two reasons it matters beyond size. First, layer cache: every change to *anything* in the build context can invalidate Docker's cache, making rebuilds slow. Excluding noise keeps the cache fresh. Second, security: a copy of `.env` baked into a layer is recoverable forever even if you delete it later, because Docker layers are content-addressed and immutable.

The one practical fact for today: write `.dockerignore` *before* your first `docker build`. Excluding `.env` is non-negotiable.

*Reference: <https://docs.docker.com/build/building/context/#dockerignore-files>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run docker-compose stacks for real FastAPI game backends — not a second teaching pass on the theory above.

- **Multi-stage Dockerfile is the default — single-stage is a 1 GB image with `gcc` in production.** The builder/runtime split takes 5 extra lines and cuts image size by 60–80%. Smaller images push faster, pull faster on a fresh VM, and have a smaller attack surface; there is no reason not to do this from day one.
- **`.dockerignore` is written *before* the first `docker build`, and `.env` is non-negotiable in that list.** Once `.env` gets baked into a layer, the secret is in the image forever — layers are content-addressed and immutable, so deleting the file in a later layer doesn't help. Treat the first build as "the audit"; if `.env` shows up in `docker history`, rotate every secret.
- **Services talk to each other by service name, never `localhost`.** Inside a container, `localhost` is the container itself; `db` resolves to the Postgres container. Every connection string in `.env` should look like `postgresql+asyncpg://app:app@db:5432/game`, and every "connection refused" in compose is this rule violated.
- **Named volumes for stateful data — never bind-mount the host filesystem for a database in dev.** `volumes: pgdata:/var/lib/postgresql/data` survives `docker compose down`, doesn't leak permission issues from the host, and travels cleanly between machines. Bind mounts are for source code under `--reload`, not for the DB.
- **Entrypoint runs `alembic upgrade head` before `exec uvicorn ...` — for single-replica deploys.** It's the simplest "the artifact brings itself up" pattern. The moment you scale to N replicas, replicas race on the migration step; switch to a one-shot init container/job *before* you go multi-replica, not after the first race.

## Exercises

### 1. Reproduce — Dockerfile + compose
- **Task:** Write a multi-stage `Dockerfile` (builder + runtime). Write `docker-compose.yml` with `api`, `db` (postgres:16), `cache` (redis:7), and named volumes. Entrypoint runs `alembic upgrade head` then `uvicorn`.
- **Definition of Done:** `docker compose up --build` results in a healthy API at `http://localhost:8000/health`.
- **Acceptance Criteria:**
  - [ ] Final image excludes build tools (multi-stage works).
  - [ ] App, db, cache communicate via service names (`postgres://db:5432`, `redis://cache:6379`).
  - [ ] `.dockerignore` excludes `.venv`, `tests/`, `.git/`, `*.pyc`, `__pycache__/`, `.env`.
  - [ ] Volumes persist across `docker compose down` + `up` (without `-v`).

### 2. Reapply — Healthcheck and dependency order
- **Task:** Add `healthcheck` for the api service. Add `depends_on` with `condition: service_healthy` so api waits for db and cache.
- **Definition of Done:** Force-stop db, restart compose, observe api waits for db.
- **Acceptance Criteria:**
  - [ ] Healthcheck script hits `/health`.
  - [ ] api does not crash if db is slow to start.

## Self-Check

- Power down your laptop, power on, `docker compose up`. Everything comes back, including data.
