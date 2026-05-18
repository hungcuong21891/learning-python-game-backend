# Day 17 — Save Storage Data Model and CRUD

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 16 — Map Firebase UID to Internal User Record](./day-16-user-provisioning.md) · Next: [Day 18 — Save Storage Validation and Conflict Handling](./day-18-save-conflict-handling.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** `PUT /me/save` accepts a JSON blob (max 64 KB) and stores it; `GET /me/save` returns it. Per-user, single slot for now.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### PostgreSQL `JSONB` Column

Postgres has two JSON column types: `JSON` (stores the raw text) and `JSONB` (stores a parsed binary representation). For game saves you almost always want `JSONB`. The `B` is for "binary": Postgres parses the JSON once on insert, stores it in a packed format, and queries against it without re-parsing.

What this gets you that plain `TEXT` does not:
- **Querying inside the blob.** `SELECT payload->'inventory'->>'gold' FROM user_saves WHERE user_id = 5;` returns the gold value without your application even loading the row. Compare to `TEXT`, where you'd have to fetch, parse in Python, and read.
- **Indexing inside the blob.** A GIN index on `payload` lets you search "all saves where `payload->>'class' = 'mage'`" in milliseconds.
- **Schema flexibility.** You don't have to define every save field upfront. Add `payload->'cosmetics'` next month and old rows simply lack the key.

Cost: writes are slightly slower (parse + reformat), and the binary form is a bit larger on disk than raw text. Worth it for anything you might want to query.

```sql
CREATE TABLE user_saves (
    user_id   BIGINT PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    payload   JSONB NOT NULL,
    version   INT NOT NULL DEFAULT 1,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

In SQLAlchemy ORM, declare the column as `mapped_column(JSONB, nullable=False)` (importing `JSONB` from `sqlalchemy.dialects.postgresql`). The ORM will auto-serialize a Python dict into JSONB on insert and hand you back a dict on select.

The one practical fact for today: `JSONB` lets you store a flexible blob *and* still query/index inside it later; cost is negligible.

*Reference: <https://www.postgresql.org/docs/current/datatype-json.html>*

### Trade-off: `JSONB` vs `TEXT`

Why even mention `TEXT`? Because if you've ever stored a serialized C# class as a string column, that's the `TEXT` approach. It works but you're throwing capabilities away.

| Concern | `JSONB` | `TEXT` |
|---------|---------|--------|
| Validate it's JSON | Postgres rejects on insert | App must parse to validate |
| Query inside blob | `payload->>'level'` works | Have to load and parse client-side |
| Indexable inside | GIN, expression indexes | No |
| Storage size | Slightly larger (decoded) | Smaller (raw bytes) |
| Insert speed | Parse cost on write | None |

The "simplicity" argument for `TEXT` is mostly that Pydantic-on-the-edge already validates JSON shape, so you might think Postgres validating it again is redundant. Counterpoint: defense in depth. If a future endpoint forgets to validate and writes garbage, `JSONB` rejects it; `TEXT` swallows it. That's a 3 a.m. bug avoided.

For our save use case (small per-user blob, occasional admin queries like "find all saves with `version >= 5`", future indexing on `payload->>'class'` for analytics), `JSONB` is the obvious choice.

The one practical fact for today: default to `JSONB`; reach for `TEXT` only when you need to store invalid-by-design or non-JSON data.

*Reference: <https://www.postgresql.org/docs/current/datatype-json.html#JSON-TYPES>*

### Pydantic `Json` Type and Body Size Limits

Pydantic v2 has two ways to accept JSON in a request body. The default — `payload: dict[str, Any]` or a typed model — already deserializes the request body from JSON. You get a Python dict. Done.

Pydantic also exposes a special `Json` type:

```python
from pydantic import BaseModel, Json
from typing import Any

class SavePut(BaseModel):
    payload: Json[Any]   # input is a JSON string that itself contains JSON
```

This is for the niche case where the field is a JSON-encoded *string-within-JSON* — for example, when an upstream service forwards a `payload: "{\"inv\":...}"`. You almost never want this for save endpoints; use a plain `dict[str, Any]` or a typed save model.

What you *do* care about today is the **request body size limit**. By default FastAPI / Starlette will accept a body of any size and stream it into memory. If a client uploads a 50 MB save, that 50 MB lives in your process. Real game saves should be small (under 64 KB is reasonable for our exercise).

The clean way to enforce that is a middleware that inspects `Content-Length` and short-circuits oversized requests with a 413 (Payload Too Large) before the body is even read:

```python
@app.middleware("http")
async def limit_body_size(request: Request, call_next):
    cl = request.headers.get("content-length")
    if cl is not None and int(cl) > 64 * 1024:
        return JSONResponse({"detail": "Payload too large"}, status_code=413)
    return await call_next(request)
```

We will revisit this with proper config on Day 24.

The one practical fact for today: accept the body as a typed model or `dict[str, Any]`, and reject oversized requests with 413 via a body-size check.

*Reference: <https://docs.pydantic.dev/latest/api/types/#pydantic.types.Json>*

### Idempotent Upsert via PUT

REST has a specific definition of *idempotent*: making the same request multiple times has the same effect as making it once. `PUT` is idempotent by contract; `POST` is not.

For "save the user's progress", that contract is exactly what you want. The client should be able to retry an upload after a network hiccup without worrying that they just doubled their save. The semantics are:

- First `PUT /me/save` with body `{...}` → row inserted.
- Second `PUT /me/save` with the *same or different* body → row updated, not duplicated.
- The endpoint always lands the database in the state described by the request, regardless of prior state.

This is "upsert" — update if exists, insert if not. In Postgres the cleanest expression is `INSERT ... ON CONFLICT (user_id) DO UPDATE SET payload = EXCLUDED.payload, version = user_saves.version + 1, updated_at = NOW() RETURNING version;`.

```python
from sqlalchemy.dialects.postgresql import insert as pg_insert

stmt = (
    pg_insert(UserSave)
    .values(user_id=user.id, payload=payload, version=1)
    .on_conflict_do_update(
        index_elements=[UserSave.user_id],
        set_={
            "payload": payload,
            "version": UserSave.version + 1,
            "updated_at": func.now(),
        },
    )
    .returning(UserSave.version)
)
new_version = await session.scalar(stmt)
```

A single round-trip, atomic, no race window. Coming from .NET / EF Core, this is roughly the equivalent of `DbContext.Database.ExecuteSqlRaw(...)` for an UPSERT, but typed and dialect-aware.

The one practical fact for today: `PUT` ends in the same state regardless of how many times you call it; implement that with Postgres `ON CONFLICT DO UPDATE` and increment `version` in the same statement.

*Reference: <https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run save-blob storage in real game backends — not a second teaching pass on the theory above.

- **`JSONB`, not `JSON`, not `TEXT` — even when you think you'll never query inside the blob.** The day someone asks "how many saves are at level > 50?" comes faster than expected. `JSONB` keeps that option open at near-zero cost; `TEXT` makes it a migration.
- **`PUT` upserts via `INSERT ... ON CONFLICT DO UPDATE` in one round-trip, never `SELECT`-then-branch.** The check-then-insert pattern has the same race as user provisioning; the upsert statement is atomic and idempotent by construction. Bonus: `RETURNING version` gives you the new version in the same query.
- **Cap body size in middleware, not just in Pydantic — and do it before parsing.** A `dict[str, Any]` field accepts anything Pydantic can parse; without a `Content-Length` check, a 50 MB payload is already in memory before validation runs. The middleware rejection at 64 KB is the upstream guard.
- **Bump `version` in the same SQL statement, not in Python.** `version = user_saves.version + 1` inside `ON CONFLICT DO UPDATE` is atomic; reading the version, adding one, writing back is not. The single-statement form is what makes Day 18's OCC actually correct.
- **Per-user, single-slot is fine for v1 — multi-slot is a deliberate later choice.** "One save per user" closes a lot of UX questions (which one wins, cross-device merging) by ignoring them. When you add slots later, do it explicitly with a `slot_id` column, not by drifting from one row per user into many.

## Exercises

### 1. Reproduce — Save model + endpoints
- **Task:** Add `UserSave(user_id pk fk -> users.id, payload JSONB, version int default 1, updated_at)`. Migration. Repo. `PUT /me/save` (upsert) and `GET /me/save`.
- **Definition of Done:** Round-trip works for any JSON object up to 64 KB.
- **Acceptance Criteria:**
  - [ ] PUT inserts on first call, updates on subsequent calls.
  - [ ] GET returns 404 if no save exists.
  - [ ] Payload over 64 KB returns 413 (Payload Too Large).
  - [ ] `version` increments on each PUT.

### 2. Reapply — Test the full flow
- **Task:** Pytest test that PUTs, GETs, PUTs again, GETs, asserts version progression and content.
- **Definition of Done:** Test passes; uses a mocked Firebase verification (override the `current_user` dependency).
- **Acceptance Criteria:**
  - [ ] Test does not call real Firebase.
  - [ ] Test asserts `version == 1` after first PUT and `version == 2` after second.
  - [ ] Tests run under `pytest -q` clean.

## Self-Check

- Inspect the row in psql: payload should be a real JSONB, queryable with `->`/`->>` operators.
