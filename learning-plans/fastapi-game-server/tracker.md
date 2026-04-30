# Tracker: Production FastAPI Game Backend

**Status:** active
**Started:** 2026-04-26
**Last session:** 2026-04-30 23:20
**Current day:** 4
**Total days:** 30
**Plan:** ./plan.md
**Day files:** ./days/
**Log:** ./log.md

## Progress

- [x] [Day 1 - Python Setup and Syntax for the Experienced OOP Dev](./days/day-01-python-setup.md)
- [x] [Day 2 - Functions, Modules, Packages](./days/day-02-functions-modules.md)
- [x] [Day 3 - Classes, Dataclasses, Type Hints](./days/day-03-classes-dataclasses.md)
- [ ] [Day 4 - Iterables, Comprehensions, Exceptions, File I/O](./days/day-04-iterables-exceptions-io.md)
- [ ] [Day 5 - Async/Await, Coroutines, asyncio](./days/day-05-async-asyncio.md)
- [ ] [Day 6 - HTTP/REST Refresher and First FastAPI App](./days/day-06-fastapi-first-app.md)
- [ ] [Day 7 - Path/Query/Body Params and Pydantic Models](./days/day-07-pydantic-models.md)
- [ ] [Day 8 - Dependency Injection, Middleware, Project Structure](./days/day-08-di-middleware-routers.md)
- [ ] [Day 9 - SQLAlchemy 2.0 Async + Alembic Migrations](./days/day-09-sqlalchemy-alembic.md)
- [ ] [Day 10 - PostgreSQL via Docker, Connect from FastAPI](./days/day-10-postgres-docker.md)
- [ ] [Day 11 - User CRUD and Repository Pattern](./days/day-11-user-crud-repository.md)
- [ ] [Day 12 - Review and Apply: Mini Blog API](./days/day-12-review-blog-api.md)
- [ ] [Day 13 - Pytest + httpx Async Client for API Testing](./days/day-13-pytest-httpx.md)
- [ ] [Day 14 - Firebase Auth Setup and Admin SDK](./days/day-14-firebase-auth-setup.md)
- [ ] [Day 15 - Verify Firebase ID Tokens in FastAPI](./days/day-15-firebase-token-verify.md)
- [ ] [Day 16 - Map Firebase UID to Internal User Record](./days/day-16-user-provisioning.md)
- [ ] [Day 17 - Save Storage Data Model and CRUD](./days/day-17-save-storage.md)
- [ ] [Day 18 - Save Storage Validation and Conflict Handling](./days/day-18-save-conflict-handling.md)
- [ ] [Day 19 - Server Time Endpoint and Replay Protection](./days/day-19-server-time-replay.md)
- [ ] [Day 20 - Redis Intro](./days/day-20-redis-intro.md)
- [ ] [Day 21 - Leaderboard with Redis Sorted Sets](./days/day-21-redis-leaderboard.md)
- [ ] [Day 22 - Review and Apply: End-to-End Integration Test](./days/day-22-review-e2e-test.md)
- [ ] [Day 23 - Structured Logging, Request IDs, Error Handling](./days/day-23-logging-errors.md)
- [ ] [Day 24 - CORS, Rate Limiting, Body Size, Security Headers](./days/day-24-cors-rate-limit-headers.md)
- [ ] [Day 25 - Configuration and Secrets](./days/day-25-config-secrets.md)
- [ ] [Day 26 - Dockerize the Stack with docker-compose](./days/day-26-docker-compose.md)
- [ ] [Day 27 - Connection Pooling, DB Tuning, Capacity Math](./days/day-27-pooling-capacity.md)
- [ ] [Day 28 - Deploy to a Cloud VM with Caddy + HTTPS](./days/day-28-deploy-vm-caddy.md)
- [ ] [Day 29 - Load Test with Locust + Basic Monitoring](./days/day-29-load-test-monitoring.md)
- [ ] [Day 30 - Final Assessment and Demo](./days/day-30-final-assessment.md)

## Daily Log

### Day 1 - [Python Setup and Syntax for the Experienced OOP Dev](./days/day-01-python-setup.md)
- Status: done
- Tasks:
  - [x] Theory: Python tooling, syntax, types, and pytest basics
  - [x] Exercise 1: Project bootstrap (venv + requirements.txt)
  - [x] Exercise 2: temperature_celsius_to_fahrenheit + 3 tests
  - [x] Exercise 3: Names vs C# variables write-up — SKIPPED (legacy write-up exercise, forbidden under Principle 6.6)
  - [x] Measurable goal verification
- Completed: 2026-04-28
- Time spent: ~3 sessions (estimated)
- Measurable goal met: yes — venv with Python 3.13.3 (accepted vs 3.12 spec), pytest 8.3.3 installed, temperature_celsius_to_fahrenheit with type hints, 3 separate tests pass. Theory-recall clause of goal ("explain variable binding") skipped under Principle 6.6.
- Struggles: Exercise 1 AC3 needed a hint to articulate WHY (vs WHAT) of venvs. Exercise 2 first submit bundled 3 asserts in 1 test function; resubmitted with 3 separate functions after teacher explained pytest's unit-of-failure rule.
- Breakthroughs: clean grasp of name-binding vs slot-typing; chose -40 as the negative test (the unique C/F coincidence point).
- Notes: Theory complete — all 7 sections covered (tooling/venv/pip, names vs variables, built-in types, truthiness/is vs ==, type hints, pytest). Comprehension verified at each step.

### Day 2 - [Functions, Modules, Packages](./days/day-02-functions-modules.md)
- Status: done
- Tasks:
  - [x] Theory: Functions, args/kwargs, closures, modules/packages, __main__ idiom
  - [x] Exercise 1: Package layout (gameutil with scores + strings)
  - [x] Exercise 2: CLI entrypoint with python -m
  - [x] Measurable goal verification
- Completed: 2026-04-30
- Time spent: ~1.5 hr (single session)
- Measurable goal met: yes — gameutil package with cross-package relative import (cli.py imports scores), no sys.path hacks, __name__ == "__main__" guard verified on both branches (python -m fires main, import does not).
- Struggles: Closure loop-capture comprehension ("12,12,12") needed one hint — initial guess was "10,11,12 / captured at creation". -m syntax briefly wrong ("python -m gameutil/cli.py") — cleared on second try. Filename slip in modules section (said scores.py for failing import, meant cli.py) noted but mechanism understood.
- Breakthroughs: Pinned mutable-default mechanism precisely to "stored on the function object". Asked a sharp clarifying question about no-main behavior under `python -m`, showing the model is solidifying that __name__ is the only signal, not a magic main lookup.
- Notes: Theory complete — all 4 sections cleared (functions/args/kwargs/defaults, first-class+closures, modules/packages/imports, __name__=="__main__"). Exercise 1 (package layout + tests, pytest 5/5) and Exercise 2 (cli.py with guard) cleared first submit. Goal verified empirically.

### Day 3 - [Classes, Dataclasses, Type Hints](./days/day-03-classes-dataclasses.md)
- Status: done
- Tasks:
  - [x] Theory: Python classes vs C#, dataclasses (incl. frozen), type hints, Protocol
  - [x] Exercise 1: Player and Score dataclasses
  - [x] Exercise 2: Protocol-based scorer
  - [x] Measurable goal verification
- Completed: 2026-04-30
- Time spent: ~3.5 hr (multi-session)
- Measurable goal met: yes — Player dataclass (mutable, with level_up method), Score frozen dataclass; immutability verified via pytest.raises(FrozenInstanceError); 4 tests pass across test_models.py + test_scoring.py.
- Struggles: Exercise 1 needed two resubmits. Round 1: Player wrongly declared frozen=True, level_up wrongly @classmethod, immutability test asserted on setattr return value instead of using pytest.raises, no level_up test. Round 2: fixed frozen + pytest.raises but kept @classmethod and still missing level_up test. Round 3: removed @classmethod but still no level_up test. Round 4: clean — both behaviors tested. Pattern: learner partially absorbs feedback per round; needed each issue called out explicitly and individually.
- Breakthroughs: Type hints section produced all 5 annotations correctly first try, including idiomatic `str | None = None` default pairing. Solid grasp of Protocol structural typing demonstrated by clean Exercise 2 code (no inheritance from Scorer, signature uses Scorer type) — only the test file was missed initially. Mid-theory clarification on Protocol-at-runtime ("crash comes from actual call signature mismatch, not Protocol enforcement") landed cleanly.
- Notes: Theory complete — all 4 sections cleared (Python Classes vs C#, @dataclass + frozen, Type Hints in Depth, Protocol and Structural Typing). Exercise 1 cleared on 4th submit; Exercise 2 cleared on 2nd submit. Goal verified empirically (pytest 4/4 + dataclass introspection).

### Day 4 - [Iterables, Comprehensions, Exceptions, File I/O](./days/day-04-iterables-exceptions-io.md)
- Status: in-progress
- Tasks:
  - [ ] Theory: Comprehensions/generators, iteration helpers, exceptions, context managers, pathlib/json/csv
  - [ ] Exercise 1: Read and filter CSV with custom exception
  - [ ] Exercise 2: Round-trip CSV to JSON test
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: Theory progress — covered Comprehensions and Generator Expressions, Iterating with for/enumerate/zip; next: Exceptions and try/except/else/finally + chaining.

### Day 5 - [Async/Await, Coroutines, asyncio](./days/day-05-async-asyncio.md)
- Status: not-started
- Tasks:
  - [ ] Theory: async/await, event loop, asyncio.gather/create_task, httpx async, GIL/concurrency vs parallelism
  - [ ] Exercise 1: Concurrent fetch with httpx + gather
  - [ ] Exercise 2: Sequential vs concurrent timing
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 6 - [HTTP/REST Refresher and First FastAPI App](./days/day-06-fastapi-first-app.md)
- Status: not-started
- Tasks:
  - [ ] Theory: HTTP methods/status/REST, ASGI vs WSGI, uvicorn, FastAPI quickstart, OpenAPI/Swagger
  - [ ] Exercise 1: Hello FastAPI with /health
  - [ ] Exercise 2: /version endpoint
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 7 - [Path/Query/Body Params and Pydantic Models](./days/day-07-pydantic-models.md)
- Status: not-started
- Tasks:
  - [ ] Theory: FastAPI params, Pydantic v2 + Field constraints, request vs response models, 422 vs 400
  - [ ] Exercise 1: POST /scores with ScoreIn/ScoreOut
  - [ ] Exercise 2: GET /scores/{id} with path + query params
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 8 - [Dependency Injection, Middleware, Project Structure](./days/day-08-di-middleware-routers.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Depends, APIRouter, middleware, project layout, lifespan events
  - [ ] Exercise 1: Refactor into routers
  - [ ] Exercise 2: request_id dependency + logging middleware
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 9 - [SQLAlchemy 2.0 Async + Alembic Migrations](./days/day-09-sqlalchemy-alembic.md)
- Status: not-started
- Tasks:
  - [ ] Theory: SQLAlchemy 2.0 ORM (DeclarativeBase), async engine/AsyncSession, Alembic, ORM + SQLite-first rationale
  - [ ] Exercise 1: Define User and migrate
  - [ ] Exercise 2: Add ScoreEntry with foreign key
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 10 - [PostgreSQL via Docker, Connect from FastAPI](./days/day-10-postgres-docker.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Why PostgreSQL for game backend, Docker basics (image/container/volume), postgres container, asyncpg DSN
  - [ ] Exercise 1: Run PG and migrate
  - [ ] Exercise 2: GET /users/{id}
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 11 - [User CRUD and Repository Pattern](./days/day-11-user-crud-repository.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Repository pattern, SQLAlchemy 2.0 select() style, unique constraint to 409 mapping
  - [ ] Exercise 1: Repository module for users
  - [ ] Exercise 2: Wire POST + GET endpoints
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 12 - [Review and Apply: Mini Blog API](./days/day-12-review-blog-api.md)
- Status: not-started
- Tasks:
  - [ ] Re-read prior code from Days 6-11
  - [ ] Exercise 1: Posts feature end-to-end (model + migration + repo + router + endpoints)
  - [ ] Measurable goal verification (60-second flow narration)
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 13 - [Pytest + httpx Async Client for API Testing](./days/day-13-pytest-httpx.md)
- Status: not-started
- Tasks:
  - [ ] Theory: httpx ASGITransport, pytest-asyncio, fixtures (yield/scope), FastAPI dependency overrides
  - [ ] Exercise 1: First API test against temp SQLite
  - [ ] Exercise 2: 409 conflict and 404 not-found cases
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 14 - [Firebase Auth Setup and Admin SDK](./days/day-14-firebase-auth-setup.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Firebase Auth overview, sign-in providers, ID tokens, Admin SDK creds, OAuth boundary
  - [ ] Exercise 1: Auth flow diagram
  - [ ] Exercise 2: Firebase project + Admin SDK install
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 15 - [Verify Firebase ID Tokens in FastAPI](./days/day-15-firebase-token-verify.md)
- Status: not-started
- Tasks:
  - [ ] Theory: verify_id_token semantics, HTTPBearer, 401 vs 403, revocation/error cases
  - [ ] Exercise 1: current_firebase_user dependency + /me/firebase
  - [ ] Exercise 2: Test with a real ID token
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 16 - [Map Firebase UID to Internal User Record](./days/day-16-user-provisioning.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Just-in-time provisioning, first-sign-in race conditions, get-or-create in async SQLAlchemy
  - [ ] Exercise 1: get_or_create_by_firebase + current_user dep
  - [ ] Exercise 2: GET /me
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 17 - [Save Storage Data Model and CRUD](./days/day-17-save-storage.md)
- Status: not-started
- Tasks:
  - [ ] Theory: PostgreSQL JSONB, Pydantic Json + body size limits, idempotent upsert via PUT
  - [ ] Exercise 1: UserSave model + endpoints (PUT/GET)
  - [ ] Exercise 2: Pytest for full save flow
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 18 - [Save Storage Validation and Conflict Handling](./days/day-18-save-conflict-handling.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Optimistic concurrency control, HTTP If-Match/ETag, multi-device save trade-off
  - [ ] Exercise 1: ETag + If-Match on save endpoints
  - [ ] Exercise 2: Pytest cases for blind/match/mismatch branches
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 19 - [Server Time Endpoint and Replay Protection](./days/day-19-server-time-replay.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Untrusted client time, HMAC for short-payload signing, token shape/skew/monotonicity, HMAC vs JWT
  - [ ] Exercise 1: Signed time token (GET /time + verify helper)
  - [ ] Exercise 2: Apply X-Time-Token to POST /scores
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 20 - [Redis Intro](./days/day-20-redis-intro.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Why Redis (in-memory, sorted sets), data types, TTL/expiration, redis-py async client + pooling
  - [ ] Exercise 1: Run Redis + connect (lifespan + ping)
  - [ ] Exercise 2: Demo /cache endpoints with TTL
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 21 - [Leaderboard with Redis Sorted Sets](./days/day-21-redis-leaderboard.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Sorted sets (ZADD/ZSCORE/ZREVRANGE/ZREVRANK), O(log N) ops, best-score with ZADD GT, score-encoding tiebreakers
  - [ ] Exercise 1: Submit + top-N endpoints
  - [ ] Exercise 2: Around-me endpoint
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 22 - [Review and Apply: End-to-End Integration Test](./days/day-22-review-e2e-test.md)
- Status: not-started
- Tasks:
  - [ ] Re-read prior code from Days 14-21
  - [ ] Exercise 1: test_full_user_journey end-to-end pytest
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 23 - [Structured Logging, Request IDs, Error Handling](./days/day-23-logging-errors.md)
- Status: not-started
- Tasks:
  - [ ] Theory: structlog/stdlib JSON logging, contextvars per-request context, FastAPI exception handlers
  - [ ] Exercise 1: JSON logging + request_id middleware
  - [ ] Exercise 2: Custom exception handler with safe response
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 24 - [CORS, Rate Limiting, Body Size, Security Headers](./days/day-24-cors-rate-limit-headers.md)
- Status: not-started
- Tasks:
  - [ ] Theory: CORS + CORSMiddleware, slowapi rate limiting, body size enforcement, baseline security headers
  - [ ] Exercise 1: CORS + rate limiting wired
  - [ ] Exercise 2: Body size + headers + remove debug endpoints
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 25 - [Configuration and Secrets](./days/day-25-config-secrets.md)
- Status: not-started
- Tasks:
  - [ ] Theory: pydantic-settings, 12-factor config, secret hygiene
  - [ ] Exercise 1: Centralized Settings class replacing direct env reads
  - [ ] Exercise 2: Audit for secret leaks + .env.example
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 26 - [Dockerize the Stack with docker-compose](./days/day-26-docker-compose.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Multi-stage Dockerfile, docker-compose.yml, migration entrypoint vs init container, .dockerignore
  - [ ] Exercise 1: Dockerfile + compose file (api/db/cache)
  - [ ] Exercise 2: Healthcheck + dependency order
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 27 - [Connection Pooling, DB Tuning, Capacity Math](./days/day-27-pooling-capacity.md)
- Status: not-started
- Tasks:
  - [ ] Theory: SQLAlchemy pool_size/max_overflow/pre_ping, PG max_connections cost, asyncio + uvicorn workers, capacity math
  - [ ] Exercise 1: Tune pool sizes and PG max_connections
  - [ ] Exercise 2: Capacity write-up for 1000 CCU
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 28 - [Deploy to a Cloud VM with Caddy + HTTPS](./days/day-28-deploy-vm-caddy.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Cloud VM choice (DO/Hetzner/Fly), SSH/key auth/ufw, Caddy reverse proxy + auto-HTTPS, DNS A record
  - [ ] Exercise 1: Provision VM + Caddy + DNS + deploy
  - [ ] Exercise 2: Live token verification call against deployed URL
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 29 - [Load Test with Locust + Basic Monitoring](./days/day-29-load-test-monitoring.md)
- Status: not-started
- Tasks:
  - [ ] Theory: Locust basics, smoke vs load vs stress, monitoring (htop/docker stats/pg_stat_activity), p95 vs average
  - [ ] Exercise 1: Locustfile + 5-minute 500-user smoke
  - [ ] Exercise 2: Tune one bottleneck and re-measure
  - [ ] Measurable goal verification
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

### Day 30 - [Final Assessment and Demo](./days/day-30-final-assessment.md)
- Status: not-started
- Tasks:
  - [ ] Step 1: Sign in via Google or email/pw on client
  - [ ] Step 2: GET /me against deployed HTTPS URL
  - [ ] Step 3: GET /time, get a time token
  - [ ] Step 4: PUT save with If-Match
  - [ ] Step 5: Submit 3 scores with valid time token
  - [ ] Step 6: Submit a score with stale time token (expect 401)
  - [ ] Step 7: GET leaderboard top 10
  - [ ] Step 8: GET around-me window 3
  - [ ] Step 9: 1-min mini locust at 100 users (<1% errors)
  - [ ] Final: Explain score-submission lifecycle in 5 minutes
- Completed: -
- Time spent: -
- Measurable goal met: -
- Struggles: -
- Breakthroughs: -
- Notes: -

## Open Questions

<!-- Append items here when the learner gets stuck on something to revisit. -->

## Checkpoints

- Day 5: Python comfortable (write, run, test) - pending
- Day 13: FastAPI + DB + tests loop closed - pending
- Day 22: All game features integrated and tested - pending
- Day 28: Deployed to public HTTPS - pending
- Day 30: Final assessment - pending

## Adjustments

<!-- Append-only log. Format:
- YYYY-MM-DD: <change> - <reason>
-->
- 2026-04-26: Restructured plan into per-day files under ./days/ - learner request for browsable, single-day-at-a-time format. plan.md is now an index; tracker links each day to its detailed file.
- 2026-04-27: Collapsed all per-day theory tasks into ONE umbrella `Theory: <day-theme summary>` task per day - learner feedback that long theory checklists were boring. Day file `### <Concept>` sections are unchanged; teacher still walks them inline. Mid-theory progress now tracked in each day's `Notes` field. Day 1 keeps in-progress with Notes recording the venv/pip section already covered. Skill files (SKILL.md, references/tracker-format.md, assets/tracker-template.md) updated to enforce the new rule for future plans.
- 2026-04-27: Added companion `log.md` (append-only activity log) and seeded it with backfilled entries reconstructed from tracker state. Future events will be paired-saved (tracker tick + log append) per skill rules.
- 2026-04-28: Skill rule added (Principle 6.5 rule 3): no theory-recall ACs in exercises. Day 1 Exercise 1 AC3 ("explain why venv beats global pip") was a legacy violation — graded once via Socratic, future days handled lazily.
- 2026-04-28: Skill rule added (Principle 6.6): exercises must produce real engineering artifacts that move the goal closer; learning-journal write-ups forbidden. Day 1 Exercise 3 (notes/day-01.md write-up) auto-skipped as legacy. Other days with similar patterns (14, 19, 24, 25, 27, 29, 30) handled lazily. Exercise grading also tightened: teacher does the explaining, no quizzes / leading questions to learner during exercise grading.
