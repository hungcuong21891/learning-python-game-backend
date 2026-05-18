# Day 10 — PostgreSQL via Docker, Connect from FastAPI

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 09 — SQLAlchemy 2.0 Async + Alembic](./day-09-sqlalchemy-alembic.md) · Next: [Day 11 — User CRUD and Repository Pattern](./day-11-user-crud-repository.md)

**Phase:** 2 — FastAPI & Backend Core

**Measurable goal:** Run PostgreSQL 16 in Docker, point Alembic at it, re-run migrations, and have a FastAPI endpoint `GET /users/{id}` that reads a real row from PG.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Why PostgreSQL for a Game Backend

PostgreSQL is a 30-year-old, ACID-compliant, open-source relational database that has eaten the back-end world. For a game backend specifically, four properties matter:

1. **Real transactions.** A score submission that updates a leaderboard, increments a counter, and writes an audit row either all happen or none happen. SQLite can do this but only with one writer at a time; PostgreSQL does it with hundreds of concurrent connections.
2. **`JSONB` columns.** Game saves are messy — versioned blobs whose schema changes every patch. `JSONB` lets you store the blob as queryable, indexable JSON without giving up the surrounding structured columns. We'll use this on Day 17.
3. **Strong types and constraints.** `CHECK`, `UNIQUE`, `FOREIGN KEY ... ON DELETE CASCADE` are enforced by the DB, not by hopeful application code. Bad data does not get in.
4. **Mature operational tooling.** `pg_dump`, `pg_restore`, logical replication, point-in-time recovery, `EXPLAIN ANALYZE`. When something goes wrong at 2 AM, the toolbox is deep.

Coming from a Unity background you may have only ever touched Firebase Realtime DB or PlayerPrefs. Postgres is a different universe — server-based, schema-driven, query-language-driven. It's also the universe every backend role in the industry expects you to know.

The one practical fact for today: PG is the storage layer for users, scores, saves, and everything else with persistence requirements. Redis (Phase 3) handles only ephemeral leaderboard state.

*Reference: <https://www.postgresql.org/docs/current/intro-whatis.html>*

### Docker Basics: Image, Container, Volume

Docker is the de-facto way to run server software locally without installing it natively. Three terms you must keep straight:

- **Image** — a read-only template. Think "compiled binary plus its dependencies and OS files, frozen". `postgres:16` is an image.
- **Container** — a *running* instance of an image. You can start, stop, restart, delete a container; the image stays untouched. Multiple containers can run from the same image, each isolated.
- **Volume** — a named, persistent disk attached to a container. By default a container's filesystem is *ephemeral*: delete the container, lose the data. A volume survives container deletes. For a database, you always attach a volume — otherwise every `docker rm` wipes your DB.

The closest .NET analogy is iffy because .NET doesn't really have one — perhaps a NuGet package (image) installed into a project (container) using files in a known location (volume), but that mostly understates the isolation. Unity terms: image is a Prefab asset, container is the GameObject instance in the scene, volume is its serialized state.

The one practical fact for today: `docker run` with `-v gamepg-data:/var/lib/postgresql/data` keeps your DB across restarts. Without it, your data dies with the container.

*Reference: <https://docs.docker.com/get-started/overview/>*

### `docker run` for Postgres

The official `postgres` image on Docker Hub is preconfigured: pass a password via env var, expose port 5432, attach a volume for the data directory, and you have a running database. The full incantation:

```bash
docker run \
  --name gamepg \
  -e POSTGRES_PASSWORD=devpw \
  -p 5432:5432 \
  -v gamepg-data:/var/lib/postgresql/data \
  -d postgres:16
```

Reading flag by flag:
- `--name gamepg` gives the container a stable name. Without this Docker picks a random one like `wonderful_einstein`.
- `-e POSTGRES_PASSWORD=devpw` sets the `postgres` superuser password. The image refuses to start without it. Dev only — prod gets a real secret.
- `-p 5432:5432` maps host port 5432 to container port 5432. Now `localhost:5432` reaches PG.
- `-v gamepg-data:/var/lib/postgresql/data` attaches a *named* volume called `gamepg-data` at PG's data dir. First time, Docker creates the volume; subsequent runs reuse it. Your data survives `docker stop` / `docker rm`.
- `-d` runs detached (background). Drop this flag to see logs in your terminal.
- `postgres:16` is the image and tag (PG major version 16).

After this, `docker ps` shows it running, `docker logs gamepg` tails its output, `docker stop gamepg` halts it without deleting the container, and `docker rm gamepg` deletes the container (the volume stays — that's the whole point).

The one practical fact for today: name the container, pin the major version, attach a named volume. Those three habits prevent 80% of "I lost my data" pain.

*Reference: <https://hub.docker.com/_/postgres>*

### `asyncpg` Driver and DSN Format

A *driver* is the library that speaks the database's wire protocol. PostgreSQL has two main Python drivers:

- **`psycopg`** (formerly `psycopg2`, now `psycopg3`) — the classic, sync by default, async-capable in v3, broadest feature support.
- **`asyncpg`** — async-native, written in Cython, roughly 3× faster than `psycopg` for typical workloads. It speaks the binary PG protocol directly and is the preferred driver when you're already in async land.

We use `asyncpg`. SQLAlchemy needs to know which driver to use, and the way you tell it is by extending the URL scheme:

```
postgresql+asyncpg://user:password@host:port/database
```

That `+asyncpg` after `postgresql` is the dialect-plus-driver tag. Without it, SQLAlchemy assumes `psycopg2` (sync) and your async session blows up at startup. Concrete example for our setup:

```
postgresql+asyncpg://postgres:devpw@localhost:5432/postgres
```

In code, you read this from an env var so the value is configurable per environment:

```python
import os
DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_async_engine(DATABASE_URL)
```

The one practical fact for today: the DSN goes in `DATABASE_URL`. The string has *four* tokens you can mistype: scheme+driver, credentials, host:port, db name. Get them right once and the rest is just SQL.

*Reference: <https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#module-sqlalchemy.dialects.postgresql.asyncpg>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run PostgreSQL-in-Docker for local dev in real backend services — not a second teaching pass on the theory above.

- **Always attach a named volume to the PG container; never rely on the container's ephemeral filesystem.** `-v gamepg-data:/var/lib/postgresql/data` is the difference between "I `docker rm`'d and lost three days of seed data" and "I `docker rm`'d and re-ran in 30 seconds". The volume is free; the data isn't.
- **Pin the PG major version (`postgres:16`), never `postgres:latest`.** A surprise jump from 15 → 16 in `latest` will swallow your data dir because the format changed. Pin it everywhere it appears — Dockerfile, compose, CI — and bump deliberately.
- **`DATABASE_URL` lives in an env var from day one, even when the value never changes locally.** The moment you point at staging or prod, every line that did `"postgres://localhost..."` becomes a search-and-replace. Make it configurable on day one and the migration is a one-liner.
- **`postgresql+asyncpg://` for the app, plain `postgresql://` for Alembic — and yes, that asymmetry is correct.** Alembic's `env.py` is fine with sync `psycopg`, and using the sync driver for migrations avoids the `asyncio` loop dance entirely. Don't waste a day forcing async Alembic until you genuinely need it.
- **Don't put real secrets in `POSTGRES_PASSWORD` during dev; do put a non-trivial password.** `devpw` is fine on `localhost`; `postgres` or `password` shows up in scanned-image breach corpora and gets you flagged the first time CI uploads a layer. Treat even local secrets as if a junior teammate might copy-paste them into prod.

## Exercises

### 1. Reproduce — Run PG and migrate
- **Task:** Start PG via `docker run --name gamepg -e POSTGRES_PASSWORD=devpw -p 5432:5432 -v gamepg-data:/var/lib/postgresql/data -d postgres:16`. Update `alembic.ini` and the app's DB URL via env var. Re-run `alembic upgrade head`.
- **Definition of Done:** `psql -h localhost -U postgres -d postgres -c "\dt"` lists the tables.
- **Acceptance Criteria:**
  - [ ] DB URL is read from env var `DATABASE_URL`, not hard-coded.
  - [ ] Migrations apply cleanly to fresh PG.
  - [ ] Restarting the container preserves data (volume works).

### 2. Reapply — GET /users/{id}
- **Task:** Insert one row manually via `psql`. Implement `GET /users/{id}` returning the user. Use an async session dependency.
- **Definition of Done:** Endpoint returns the inserted user; returns 404 for unknown id.
- **Acceptance Criteria:**
  - [ ] Session is injected via `Depends`.
  - [ ] Engine is created once at app lifespan startup, not per-request.
  - [ ] 404 uses `HTTPException(status_code=404)`.

## Self-Check

- `docker stop gamepg && docker start gamepg`. Endpoint still returns the user. Volume persistence proven.
