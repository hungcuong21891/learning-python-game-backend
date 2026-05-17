# Day 11 — User CRUD and Repository Pattern

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 10 — PostgreSQL via Docker](./day-10-postgres-docker.md) · Next: [Day 12 — Review and Apply: Mini Blog API](./day-12-review-blog-api.md)

**Phase:** 2 — FastAPI & Backend Core

**Measurable goal:** Expose `POST /users`, `GET /users/{id}`, `GET /users?firebase_uid=...` backed by a repository module. All DB access goes through the repository.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### The Repository Pattern

A *repository* is a thin module whose only job is to translate between domain operations ("get user by id", "create user", "find users by firebase uid") and database queries. The HTTP layer (your FastAPI router) calls the repository; the repository calls the ORM. The ORM model never leaks past the repository boundary.

Coming from C#/Java this should ring familiar — `IUserRepository` with `GetByIdAsync(int id)` is nearly identical. The pattern was popularized by Martin Fowler and shows up in nearly every large enterprise codebase.

Concretely, the layering is:

```
HTTP request
    │
    ▼
router (app/routers/users.py)        ← parses request, calls repo
    │
    ▼
repository (app/repos/users.py)      ← issues SQL via SQLAlchemy
    │
    ▼
ORM session + Postgres
```

A typical repo function:

```python
# app/repos/users.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User

async def get_by_id(session: AsyncSession, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()
```

Notice the function takes the session as an argument — it does not own it. The router gets the session from `Depends(get_session)` and hands it to the repo. That keeps the repo testable: in unit tests you pass a session connected to an in-memory SQLite or a transactional test DB.

The one practical fact for today: the repository module is the only place that imports the ORM model. Routers import the repo. That single rule prevents your codebase from rotting.

*Reference: <https://martinfowler.com/eaaCatalog/repository.html>*

### Why the Repository Pattern Earns Its Keep

Three reasons, in order of how often they bite you:

1. **Testability.** A test that calls a router function with a mocked repo runs in milliseconds with no DB. A test that calls a router function and reaches all the way to a real DB takes seconds and needs fixtures. The repo seam lets you choose per test.

2. **Single place to reason about queries.** When a query is slow in production, you go to one file and look at one function. When a column is added or renamed, one place updates. When you want to add caching ("if we already fetched this user this request, don't fetch again"), one place implements it.

3. **Swap-out, eventually.** You probably won't swap PG for Cassandra. But you might add a read replica, add a cache layer in front of reads, or move some operations to a search index. With the repo seam, those changes happen behind a stable function signature; without it, you grep every router for `select(User)`.

If you've worked in a Unity codebase that grew without service boundaries, you know what happens when game logic, networking, and persistence are all tangled in MonoBehaviours. The repo pattern is a vaccine.

The one practical fact for today: write the repo even when it feels like overkill for three functions. The discipline is the value.

*Reference: <https://www.cosmicpython.com/book/chapter_02_repository.html>*

### SQLAlchemy `select()` 2.0 Style

SQLAlchemy 2.0 replaced the legacy `session.query(User).filter(...)` API with a unified `select()` style that mirrors SQL one-to-one. You build a *statement* with `select`, optionally chain `.where()`, `.order_by()`, `.limit()`, then `await session.execute(stmt)` to run it. The result object has a few methods to extract rows:

```python
from sqlalchemy import select

# one row, may be None
stmt = select(User).where(User.firebase_uid == uid)
user = (await session.execute(stmt)).scalar_one_or_none()

# one row, raises if zero or many — useful when you've already validated
stmt = select(User).where(User.id == user_id)
user = (await session.execute(stmt)).scalar_one()

# many rows
stmt = select(User).order_by(User.created_at.desc()).limit(20)
users = (await session.execute(stmt)).scalars().all()
```

`scalar_one_or_none()` is the workhorse for "get by unique key": returns the row or `None`. `scalar_one()` returns the row or raises — use only when you know it must exist. `.scalars()` unwraps the row object to give you the actual `User` instances rather than tuples.

For inserts, you don't need `select` — just `session.add(user); await session.commit()`. For updates, you can mutate a fetched object and `commit`, or use `update(User).where(...).values(...)` for bulk updates. For deletes, `delete(User).where(...)`.

The one practical fact for today: `select(User).where(...)` then `(await session.execute(stmt)).scalar_one_or_none()`. Memorize this — you'll write it dozens of times.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html>*

### Translating Unique Constraint Violations to 409 Conflict

Your `users` table has `firebase_uid UNIQUE`. When a client tries to create a second user with the same `firebase_uid`, PostgreSQL refuses with an error like `duplicate key value violates unique constraint "users_firebase_uid_key"`. SQLAlchemy wraps this in `sqlalchemy.exc.IntegrityError`.

If you let that exception bubble unchecked, FastAPI returns 500 — which is wrong. 500 means "the server is broken". A duplicate key from a client request means "you sent something that conflicts with state I already have", which is exactly **409 Conflict**.

The pattern is a try/except at the repo or router boundary:

```python
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

@router.post("/users", response_model=UserOut, status_code=201)
async def create_user(payload: UserIn, session: AsyncSession = Depends(get_session)):
    try:
        return await users_repo.create_user(session, payload)
    except IntegrityError:
        raise HTTPException(status_code=409, detail="firebase_uid already exists")
```

You can be smarter — inspect the exception's `.orig` attribute to distinguish *which* constraint failed if there are several — but for one constraint, a flat 409 is fine. Don't try to pre-check by `select()`-ing first: that's a TOCTOU (time-of-check to time-of-use) race; two concurrent requests both see "no row" and both try to insert. Let the database decide and translate the loser's error.

The one practical fact for today: `IntegrityError` → 409. Never let it become a 500.

*Reference: <https://www.postgresql.org/docs/current/errcodes-appendix.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run CRUD + repository code in real FastAPI services — not a second teaching pass on the theory above.

- **Keep the repo dumb, the router thin.** The repo only knows SQL and returns ORM rows; routers own the HTTP status translation. That way the same repo function is reusable from background jobs, CLI scripts, and tests without dragging FastAPI's request context along.
- **Pass the session as a parameter; never stash it on the repo.** Sessions are request-scoped and short-lived — a session stored on a module-level singleton or class attribute is the most common path to `DetachedInstanceError` and "transaction already closed" surprises in async SQLAlchemy.
- **Let the database raise on uniqueness; do not pre-`SELECT`.** `select`-then-`insert` is a TOCTOU race (two concurrent POSTs both see no row, both insert). We insert blindly, catch `IntegrityError`, translate to 409 — the unique index is the only source of truth that survives concurrency.
- **Repo signatures speak the domain, not the schema.** Prefer `get_by_firebase_uid(session, uid)` over a generic `find_user(where={"firebase_uid": uid})`. The first one tells a reader what it's for; the second one rebuilds the query builder one layer up and defeats the point of having a repo at all.
- **Default `scalar_one_or_none()` for reads; reach for `scalar_one()` only when existence is already an invariant.** `scalar_one()` raising on a missing row turns a clean 404 path into a 500 — fine after a foreign-key lookup you've already validated, dangerous on raw user input.

## Exercises

### 1. Reproduce — Repository module
- **Task:** Create `app/repos/users.py` with `async def create_user(...)`, `async def get_by_id(...)`, `async def get_by_firebase_uid(...)`.
- **Definition of Done:** Repository functions are the ONLY place that imports the `User` ORM model.
- **Acceptance Criteria:**
  - [ ] Router imports repository, not model directly.
  - [ ] All three functions are `async`.
  - [ ] `get_by_id` returns `None` if not found, not raises.

### 2. Reapply — Wire endpoints
- **Task:** Wire all three endpoints. `POST /users` returns 201; duplicate `firebase_uid` returns 409.
- **Definition of Done:** Endpoints behave per spec via Swagger.
- **Acceptance Criteria:**
  - [ ] `POST /users` with duplicate UID returns 409, not 500.
  - [ ] `GET /users?firebase_uid=...` returns the matching row or 404.
  - [ ] Pydantic schema for response excludes internal fields if any (e.g., raw timestamps in non-ISO format).

## Self-Check

- Try posting the same firebase_uid twice. Second response is a clean 409 with a JSON message.
