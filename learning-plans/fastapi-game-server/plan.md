# Learning Plan: Production FastAPI Game Backend

**Created:** 2026-04-26
**Timeframe:** 30 days at ~1.5 hr/day (~45 hours)
**Plan path:** learning-plans/fastapi-game-server/plan.md
**Tracker:** [tracker.md](./tracker.md)
**Day files:** [days/](./days/)

## Learner Profile

- **General background:** 10 years Unity game dev; strong C# and Java; comfortable with OOP, generics, type systems, IDE-driven dev
- **Field experience:** REST API *consumer* (called APIs from Unity clients). No Python. No backend production. No PostgreSQL. No Redis. No FastAPI. No Docker production deploys.
- **Calibrated start level:** Strong programmer, beginner in Python and backend. Treat as advanced learner for syntax/OOP transfer; treat as beginner for backend architecture, async runtime, persistence, and deployment.

## Outcome (Final Measurable Goal)

By Day 30, the learner can demonstrate a deployed, public-HTTPS FastAPI game backend that:
1. Authenticates a request bearing a Firebase ID token (issued by Google, Facebook, or email/pw sign-in flow on a client) and rejects requests without one.
2. Stores and returns a per-user save blob (JSON, versioned, conflict-checked).
3. Returns a server time endpoint with monotonic, signed-token replay protection.
4. Accepts score submissions from authenticated users, exposes top-N and "around-me" leaderboard reads backed by Redis sorted sets.
5. Runs in Docker Compose locally and on a single cloud VM behind Caddy with HTTPS.
6. Survives a 5-minute locust load test at 500 concurrent virtual users without errors above 1% and p95 latency under 300ms on the read paths.

## Curriculum Map

| Phase | Days | Theme |
|-------|------|-------|
| 1 - Python Foundations | 1-5 | Python idioms for an experienced OOP dev; tooling; async basics |
| 2 - FastAPI & Backend Core | 6-13 | HTTP/REST, FastAPI, Pydantic, SQLAlchemy 2.0 async, PostgreSQL, project layout, testing |
| 3 - Game Backend Features | 14-22 | Firebase Auth verification, save storage, server time, Redis leaderboard, integration tests |
| 4 - Production Hardening | 23-27 | Logging, security, config, Docker, performance tuning |
| 5 - Deploy & Final | 28-30 | VM deployment, load test, end-to-end demonstration |

Review days at Day 12 and Day 22 fold prior skills into integrated exercises.

## Day-by-Day Index

### Phase 1 — Python Foundations
- [Day 01 — Python Setup and Syntax for the Experienced OOP Dev](./days/day-01-python-setup.md)
- [Day 02 — Functions, Modules, Packages](./days/day-02-functions-modules.md)
- [Day 03 — Classes, Dataclasses, Type Hints](./days/day-03-classes-dataclasses.md)
- [Day 04 — Iterables, Comprehensions, Exceptions, File I/O](./days/day-04-iterables-exceptions-io.md)
- [Day 05 — Async/Await, Coroutines, asyncio](./days/day-05-async-asyncio.md)

### Phase 2 — FastAPI & Backend Core
- [Day 06 — HTTP/REST Refresher and First FastAPI App](./days/day-06-fastapi-first-app.md)
- [Day 07 — Path/Query/Body Params and Pydantic Models](./days/day-07-pydantic-models.md)
- [Day 08 — Dependency Injection, Middleware, Project Structure](./days/day-08-di-middleware-routers.md)
- [Day 09 — SQLAlchemy 2.0 Async + Alembic Migrations](./days/day-09-sqlalchemy-alembic.md)
- [Day 10 — PostgreSQL via Docker, Connect from FastAPI](./days/day-10-postgres-docker.md)
- [Day 11 — User CRUD and Repository Pattern](./days/day-11-user-crud-repository.md)
- [Day 12 — Review and Apply: Mini Blog API](./days/day-12-review-blog-api.md)
- [Day 13 — Pytest + httpx Async Client for API Testing](./days/day-13-pytest-httpx.md)

### Phase 3 — Game Backend Features
- [Day 14 — Firebase Auth Setup and Admin SDK](./days/day-14-firebase-auth-setup.md)
- [Day 15 — Verify Firebase ID Tokens in FastAPI](./days/day-15-firebase-token-verify.md)
- [Day 16 — Map Firebase UID to Internal User Record](./days/day-16-user-provisioning.md)
- [Day 17 — Save Storage Data Model and CRUD](./days/day-17-save-storage.md)
- [Day 18 — Save Storage Validation and Conflict Handling](./days/day-18-save-conflict-handling.md)
- [Day 19 — Server Time Endpoint and Replay Protection](./days/day-19-server-time-replay.md)
- [Day 20 — Redis Intro](./days/day-20-redis-intro.md)
- [Day 21 — Leaderboard with Redis Sorted Sets](./days/day-21-redis-leaderboard.md)
- [Day 22 — Review and Apply: End-to-End Integration Test](./days/day-22-review-e2e-test.md)

### Phase 4 — Production Hardening
- [Day 23 — Structured Logging, Request IDs, Error Handling](./days/day-23-logging-errors.md)
- [Day 24 — CORS, Rate Limiting, Body Size, Security Headers](./days/day-24-cors-rate-limit-headers.md)
- [Day 25 — Configuration and Secrets](./days/day-25-config-secrets.md)
- [Day 26 — Dockerize the Stack with docker-compose](./days/day-26-docker-compose.md)
- [Day 27 — Connection Pooling, DB Tuning, Capacity Math](./days/day-27-pooling-capacity.md)

### Phase 5 — Deploy & Final
- [Day 28 — Deploy to a Cloud VM with Caddy + HTTPS](./days/day-28-deploy-vm-caddy.md)
- [Day 29 — Smoke Tests, Basic Load Test, Monitoring Sanity](./days/day-29-load-test-monitoring.md)
- [Day 30 — Final Assessment](./days/day-30-final-assessment.md)

## Final Assessment Summary

End-to-end demonstration on the deployed HTTPS instance: sign in → fetch profile → fetch server-time token → PUT save (with `If-Match`) → submit scores → reject stale time token → leaderboard top-N and around-me → 1-minute mini load test. Full criteria in [Day 30](./days/day-30-final-assessment.md).

If failed: log in tracker `Adjustments`. Either extend by recovery days or mark partial — do NOT pretend it passed.

## How To Use These Files

- **Each day file is self-contained:** read it fully *before* the lesson, then keep it open during exercises.
- **Tracker is the live state:** I tick task checkboxes as you complete each item. Don't edit the tracker by hand mid-lesson — let me drive it so the `continue` resume logic stays correct.
- **Notes folder:** `notes/day-XX*.md` files referenced in some exercises are yours to write. Create them under `learning-plans/fastapi-game-server/notes/` (the folder is created on first use).
- **Solutions folder:** all your code lives in `game-backend/` (Day 1 creates it). Tests in `game-backend/tests/`. I never touch this folder — it's your work.

## References

### Primary Documentation
- Python: https://docs.python.org/3/
- FastAPI: https://fastapi.tiangolo.com/
- Pydantic v2: https://docs.pydantic.dev/latest/
- SQLAlchemy 2.0: https://docs.sqlalchemy.org/en/20/
- Alembic: https://alembic.sqlalchemy.org/en/latest/
- PostgreSQL: https://www.postgresql.org/docs/current/
- Redis: https://redis.io/docs/
- Firebase Admin Python: https://firebase.google.com/docs/admin/setup
- Firebase ID token verification: https://firebase.google.com/docs/auth/admin/verify-id-tokens
- httpx: https://www.python-httpx.org/
- Pytest: https://docs.pytest.org/en/stable/
- pytest-asyncio: https://pytest-asyncio.readthedocs.io/
- structlog: https://www.structlog.org/en/stable/
- slowapi: https://slowapi.readthedocs.io/
- Docker: https://docs.docker.com/
- Caddy: https://caddyserver.com/docs/
- Locust: https://docs.locust.io/en/stable/

### Recommended Books / Tutorials
- "Architecture Patterns with Python" (Cosmic Python) — free online: https://www.cosmicpython.com/book/preface.html
- Real Python FastAPI tutorials: https://realpython.com/tutorials/fastapi/

### Community
- FastAPI GitHub Discussions: https://github.com/tiangolo/fastapi/discussions
- r/FastAPI on Reddit
- Python Discord: https://pythondiscord.com/
