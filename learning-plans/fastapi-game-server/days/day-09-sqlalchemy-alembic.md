# Day 09 — SQLAlchemy 2.0 Async + Alembic Migrations

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 08 — DI, Middleware, Project Structure](./day-08-di-middleware-routers.md) · Next: [Day 10 — PostgreSQL via Docker](./day-10-postgres-docker.md)

**Phase:** 2 — FastAPI & Backend Core

**Measurable goal:** Define a `User` ORM model, create an Alembic migration that creates its table, and apply it against a local SQLite database. Show the schema with `alembic current` and a SQL inspect.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### SQLAlchemy 2.0 ORM with `DeclarativeBase`

SQLAlchemy is the dominant Python ORM. Closest analogues: Entity Framework Core in .NET, Hibernate/JPA in Java. You declare classes that map to tables, the ORM handles SQL generation, identity tracking, and change detection. SQLAlchemy 2.0 (the version we use) introduced a typed declarative style that finally feels native to a strongly-typed-language brain.

The core idea is a *base class* every model inherits from:

```python
from datetime import datetime, UTC
from sqlalchemy import String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    firebase_uid: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
```

`Mapped[T]` is the type hint that SQLAlchemy reads to figure out nullability and Python type. `mapped_column(...)` carries the SQL-side details: column type, constraints, indexes, defaults. The result is a class that is simultaneously a DTO (you can `User(firebase_uid="abc", ...)`) and a row mapper (the ORM uses the same class to read from and write to the `users` table).

If `T` in `Mapped[T]` is non-`Optional`, the column is `NOT NULL`. If it's `Optional[T]` or `T | None`, it's nullable. That single rule eliminates a lot of boilerplate.

The one practical fact for today: every model inherits from one shared `Base`. Alembic later compares this `Base.metadata` against the live database to autogenerate migrations.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/quickstart.html>*

### Async Engine and `AsyncSession`

FastAPI is async, so we want an async DB driver too — otherwise every query blocks the event loop and your throughput collapses. SQLAlchemy 2.0 supports async via `create_async_engine` and `AsyncSession`. The shape mirrors the sync API but every IO call is `await`-ed.

```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

DATABASE_URL = "sqlite+aiosqlite:///./dev.db"          # async SQLite
engine = create_async_engine(DATABASE_URL, echo=False)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

async def get_session() -> AsyncSession:
    async with SessionLocal() as session:
        yield session
```

A *session* is a unit-of-work. You add objects, query, then `commit()` or `rollback()`. One session per HTTP request is the standard pattern — the FastAPI `Depends(get_session)` generator wires that up cleanly: setup before `yield`, teardown after.

`expire_on_commit=False` is a small but important setting: by default SQLAlchemy expires (invalidates) all loaded objects after a commit so that the next access reloads from DB. In an async web request that's almost never what you want — you commit at the end and immediately serialize the object back to JSON. With expiration on, that serialization triggers an extra round-trip per attribute. Turn it off.

The one practical fact for today: `engine` is created once at startup, `session` per request. Never share a session between requests.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html>*

### Why We Use an ORM

You could write raw SQL with `asyncpg` directly. People do, and it's fine for some shapes. But for a backend with many tables and a multi-month lifespan, an ORM earns its keep on three fronts:

1. **Type-safe access.** `user.display_name` autocompletes; a typo is a static error. Raw SQL strings hide typos until runtime.
2. **Migrations.** With Alembic (next concept), schema changes become diffable, reviewable, reversible Python files. Hand-managed `ALTER TABLE` scripts get out of sync between dev and prod within a quarter.
3. **Portability.** Your model code is the same against SQLite and PostgreSQL. Today we develop on SQLite for zero-setup; tomorrow we point at PostgreSQL and the model code does not change.

The cost is a learning curve and the occasional N+1 surprise. Both are paid once. We will use the ORM throughout, but never be afraid to drop to `text("...")` for a complex query the ORM can't express well.

The one practical fact for today: the ORM is your default. Reach for raw SQL only when you've proven the ORM can't do it.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/>*

### Alembic Basics

Alembic is SQLAlchemy's migration tool. Think Entity Framework Migrations, but file-based and version-controlled. A *migration* is a Python file in `alembic/versions/` that describes a forward (`upgrade()`) and backward (`downgrade()`) schema change. Alembic tracks which ones are applied in a small table called `alembic_version`.

The four commands you'll actually type:

```bash
alembic init alembic                            # one-time scaffold
alembic revision --autogenerate -m "create users"   # diff Base.metadata vs DB, write file
alembic upgrade head                            # apply all unapplied migrations
alembic downgrade -1                            # roll back one
```

`--autogenerate` is the killer feature: it diffs your model classes against the live DB schema and writes the SQL for you. *Always* read the generated file before applying — autogenerate is good but not perfect (it misses some constraint changes, can't read your mind on renames). Edit, then `upgrade head`.

`alembic current` prints the revision id of the database; `alembic history` shows the chain of migrations. Re-running `alembic upgrade head` against an up-to-date DB is a no-op — that idempotency is what makes deploys safe.

The one practical fact for today: every schema change is a migration file, committed to git, reviewed like code. Never `ALTER TABLE` by hand on a database you care about.

*Reference: <https://alembic.sqlalchemy.org/en/latest/tutorial.html>*

### Why SQLite Today, PostgreSQL Tomorrow

SQLite is a single file on disk with no server process. `pip install aiosqlite` and you're querying — no Docker, no `pg_hba.conf`, no port. That's exactly what we want today: zero infrastructure, focus on the ORM and Alembic.

But SQLite is wrong for a production game backend. It serializes writes (one writer at a time), it has weak typing on columns (it'll happily store a string in an `INTEGER` column), it doesn't have JSONB indexing, and it doesn't run as a server you can scale. PostgreSQL fixes all of those. Tomorrow (Day 10) we boot Postgres in Docker, change the DSN, re-run `alembic upgrade head`, and the same model code works against the real database.

This is exactly why we wrote model code against SQLAlchemy and not against `aiosqlite` directly: the abstraction pays off when we swap engines tomorrow with no code change.

The one practical fact for today: today's DSN is `sqlite+aiosqlite:///./dev.db`. Tomorrow it becomes `postgresql+asyncpg://...`. The rest of the app does not notice.

*Reference: <https://www.sqlite.org/whentouse.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run SQLAlchemy + Alembic in real backend services — not a second teaching pass on the theory above.

- **Always read every autogenerated migration before applying it.** Alembic catches column adds/drops well, misses renames (it sees a drop + an add and *will* drop your data), and sometimes produces no-op churn. Treat `--autogenerate` as a draft, not a finished migration — every diff gets a human review.
- **`expire_on_commit=False` on the async session-maker, always.** The default re-issues a SELECT for each attribute you touch after commit — your "return the saved object as JSON" pattern becomes one query per field. The flag is one line; the perf delta is enormous.
- **Engine in `lifespan`, session in `Depends`, never share either across requests.** The engine owns the connection pool and lives once per process; the session is a unit of work and lives per request. Crossing the streams (one session for the whole app, or a fresh engine per request) is the classic async SQLAlchemy footgun.
- **Migrations are append-only — never edit an applied migration, write a new one.** Editing a migration that's already on someone's DB silently desyncs `alembic_version` from reality. The discipline is "broken schema? new migration that fixes it forward." Down-migrations are nice for local rollback, not a production strategy.
- **Server-side defaults for `created_at`/`updated_at`, not Python-side.** `default=lambda: datetime.now(UTC)` evaluates in your worker — fine until you have two workers with skewed clocks. `server_default=func.now()` makes Postgres the single source of truth, and the migration carries the SQL with it.

## Exercises

### 1. Reproduce — Define User and migrate
- **Task:** `pip install sqlalchemy[asyncio] aiosqlite alembic`. Create `app/db/base.py` with `Base = DeclarativeBase`. Define `User(id: int pk, firebase_uid: str unique, display_name: str, created_at: datetime)`. Init Alembic, configure it for the async URL, autogenerate and apply a migration to a SQLite file.
- **Definition of Done:** `users` table exists in `dev.db`; columns match the model.
- **Acceptance Criteria:**
  - [ ] `firebase_uid` has a unique index.
  - [ ] `created_at` defaults to `datetime.now(UTC)` server-side or model-side default.
  - [ ] `alembic upgrade head` succeeds and creates the table.
  - [ ] Re-running `alembic upgrade head` is a no-op (idempotent).

### 2. Reapply — Add a Score table linked to User
- **Task:** Add `ScoreEntry(id pk, user_id fk -> users.id, value int, submitted_at datetime)`. Generate a second migration and apply.
- **Definition of Done:** Two migrations in `alembic/versions/`; both applied.
- **Acceptance Criteria:**
  - [ ] Foreign key declared with `ondelete="CASCADE"`.
  - [ ] `submitted_at` is server-side default.
  - [ ] `alembic downgrade -1` reverses the second migration cleanly.

## Self-Check

- Open `dev.db` with `sqlite3` CLI: `.schema users` shows the columns and unique index. `alembic current` shows your latest revision id.
