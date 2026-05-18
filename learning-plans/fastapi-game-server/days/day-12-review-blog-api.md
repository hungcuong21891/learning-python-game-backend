# Day 12 — Review and Apply: Mini Blog API

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 11 — User CRUD and Repository Pattern](./day-11-user-crud-repository.md) · Next: [Day 13 — Pytest + httpx Async Client](./day-13-pytest-httpx.md)

**Phase:** 2 — FastAPI & Backend Core (Review Day)

**Measurable goal:** Build a small `posts` API (`POST /posts`, `GET /posts/{id}`, `GET /posts?author_id=...`) end-to-end without copy-pasting from prior code. Demonstrates Days 6–11.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Review Day — No New Theory

Today is a *Reframe* day. There is no new concept to learn. The point of today is to take the same building blocks you used for `users` and `scores` — Pydantic schemas, an APIRouter, a repository module, a SQLAlchemy model, an Alembic migration, dependency-injected sessions — and build a *new* feature (`posts`) end-to-end without copy-pasting from prior code.

If you cannot do that without checking the previous day's files, you have not internalised the loop yet. Build it from memory; only consult prior code to *verify* once you're done. Speed comes second; structure comes first.

A useful self-test before you start: on a piece of paper, draw the request flow for `POST /posts`. It should look something like:

```
HTTP request (JSON body)
    │
    ▼ Pydantic validates body  (schemas/post.py)
PostIn
    │
    ▼ router  (routers/posts.py)
session = Depends(get_session)
    │
    ▼ repo  (repos/posts.py)
session.add(Post(...))
    │
    ▼ Alembic-managed schema in PG
posts table
    │
    ▼ commit, refresh, return
PostOut serialized via response_model
```

If you can draw that without help, you understand the architecture. If a layer is fuzzy, re-read the corresponding day before starting.

The one practical fact for today: build the feature in the same shape as `users`. Same folders, same patterns, same naming. Consistency is what makes a codebase readable a year later.

*Reference: previous day files — [Day 06](./day-06-fastapi-first-app.md) through [Day 11](./day-11-user-crud-repository.md).*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually treat review/integration days in real backend work — not a second teaching pass on the theory above.

- **Build from memory first; consult prior code only to *verify*, never to copy-paste.** Recall is the bit that consolidates; pasting is the bit that doesn't. If you can't reproduce the `users` shape for `posts` without peeking, that is the signal to re-read the day, not to forge ahead.
- **Mirror the existing folder/naming shape exactly — `schemas/post.py`, `repos/posts.py`, `routers/posts.py`.** A reviewer scanning the diff in six months should see one feature pattern, not three personal styles. Consistency is the cheapest, most underrated dependency the codebase has.
- **Decide and document the "non-existent author" behaviour before writing the handler.** 422 (validation says no such user) vs 404 (resource lookup says no such user) vs 409 (conflict on FK) are all defensible. Pick one in the PR description; don't let the answer be "whatever happens to bubble up".
- **Re-run migrations from scratch as the final test — drop volume, recreate, `alembic upgrade head`, walk the happy path.** Local DBs drift; an apparently-working feature can still depend on a hand-applied column. The "clean room" replay is the only reliable proof your migrations describe the truth.
- **A review day's deliverable is not just code — it's the 60-second narration of request → router → repo → DB without notes.** If you can give that talk smoothly, you've integrated Phase 2. If not, that's the gap to close before moving on.

## Exercises

### 1. Reframe — Posts feature
- **Task:** Add `Post(id, author_id fk -> users.id, title, body, created_at)`. Migration. Repository. Router. Endpoints with Pydantic schemas.
- **Definition of Done:** All three endpoints work; foreign key enforced; non-existent author returns 422 (validation) or 404 (not found) — your choice, document it.
- **Acceptance Criteria:**
  - [ ] Repository module `app/repos/posts.py` has at least 3 functions.
  - [ ] Migration adds the table; Alembic head is the new revision.
  - [ ] Posting under a non-existent `author_id` yields a clean error, not a 500.
  - [ ] Learner explains the data flow request → router → repo → session → DB in 60 seconds without notes.

## Self-Check

- Drop your DB volume, recreate, run migrations from scratch, manually walk through all endpoints in Swagger. End-to-end works = you have the loop.
