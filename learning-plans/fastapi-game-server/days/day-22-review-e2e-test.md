# Day 22 — Review and Apply: End-to-End Integration Test

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 21 — Leaderboard with Redis Sorted Sets](./day-21-redis-leaderboard.md) · Next: [Day 23 — Structured Logging, Request IDs, Error Handling](./day-23-logging-errors.md)

**Phase:** 3 — Game Backend Features (Phase 3 wraps up here, Review Day)

**Measurable goal:** A single pytest test signs in (mocked Firebase), submits a save, submits 3 scores, fetches the leaderboard, all in one flow. Demonstrates Days 14–21.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Review Day — No New Theory

Today is a Review-and-Apply day. There is no new concept being introduced; the goal is to glue together everything from Days 14–21 (Firebase auth, save storage, server time tokens, Redis leaderboards) into one end-to-end pytest that exercises the whole stack in a single user journey.

Before you start the exercises, re-skim — in this order — the Background Theory of Day 13 (`pytest` + `httpx.AsyncClient`), Day 15 (Firebase token verification and dependency overrides), Day 19 (server time tokens and the `X-Time-Token` header contract), and Day 21 (`ZADD GT`, `ZREVRANGE`, `ZREVRANK`). Those are the four pieces you will be wiring together.

The single new mental model to bring in is **dependency overrides for an integration test**. FastAPI lets you replace any `Depends(...)` in your app with a test fixture using `app.dependency_overrides[real_dep] = fake_dep`. We use this to swap "verify a real Firebase token" with "return a hardcoded user object" — every other layer (Postgres, Redis, the time-token signer, the leaderboard service) runs *for real*. That is the whole point of an end-to-end test: replace only the boundaries you cannot afford to hit (third-party APIs, the public internet) and let the rest of the stack run as it will in production.

The one practical fact for today: override Firebase, run everything else for real, assert against actual response bodies — not just status codes.

*Reference: <https://fastapi.tiangolo.com/advanced/testing-dependencies/>*

## Exercises

### 1. Reframe — End-to-end pytest
- **Task:** In `tests/test_e2e.py`, write `test_full_user_journey` that exercises: provision user, PUT save, GET save, submit time-token-protected score x 3, GET leaderboard top 5, GET around-me.
- **Definition of Done:** Single test passes; covers at least 8 distinct endpoint calls.
- **Acceptance Criteria:**
  - [ ] Test uses dependency overrides for Firebase (no real Firebase calls).
  - [ ] Test uses a real Redis (running in Docker) and a temp PG schema or temp SQLite if your repos are DB-agnostic.
  - [ ] Test runs under 5 seconds wall clock.
  - [ ] Test asserts at least 6 distinct conditions (not just status codes).

## Self-Check

- Delete and recreate test infra; rerun. Single command, single pass.
