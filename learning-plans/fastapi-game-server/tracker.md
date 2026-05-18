# Tracker: Production FastAPI Game Backend

**Status:** active
**Started:** 2026-04-26
**Last session:** 2026-05-16 23:38
**Current day:** 11
**Total days:** 30
**Plan:** ./plan.md
**Day files:** ./days/
**Log:** ./log.md

## Progress

- [x] [Day 1 - Python Setup and Syntax for the Experienced OOP Dev](./days/day-01-python-setup.md)
- [x] [Day 2 - Functions, Modules, Packages](./days/day-02-functions-modules.md)
- [x] [Day 3 - Classes, Dataclasses, Type Hints](./days/day-03-classes-dataclasses.md)
- [x] [Day 4 - Iterables, Comprehensions, Exceptions, File I/O](./days/day-04-iterables-exceptions-io.md)
- [x] [Day 5 - Async/Await, Coroutines, asyncio](./days/day-05-async-asyncio.md)
- [x] [Day 6 - HTTP/REST Refresher and First FastAPI App](./days/day-06-fastapi-first-app.md)
- [x] [Day 7 - Path/Query/Body Params and Pydantic Models](./days/day-07-pydantic-models.md)
- [x] [Day 8 - Dependency Injection, Middleware, Project Structure](./days/day-08-di-middleware-routers.md)
- [x] [Day 9 - SQLAlchemy 2.0 Async + Alembic Migrations](./days/day-09-sqlalchemy-alembic.md)
- [x] [Day 10 - PostgreSQL via Docker, Connect from FastAPI](./days/day-10-postgres-docker.md)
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
- Status: done
- Tasks:
  - [x] Theory: Comprehensions/generators, iteration helpers, exceptions, context managers, pathlib/json/csv
  - [x] Exercise 1: Read and filter CSV with custom exception
  - [x] Exercise 2: Round-trip CSV to JSON test
  - [x] Measurable goal verification
- Completed: 2026-05-01
- Time spent: ~7 hr (multi-session)
- Measurable goal met: yes — summarize_scores reads CSV, filters by min_score, groups by player (max-per-player); write_summary outputs pretty JSON with parents-mkdir; missing file propagates FileNotFoundError; bad row raises BadRowError with original ValueError preserved as __cause__. 4/4 pytest tests green.
- Struggles: Surrendered Exercise 1 on 2026-05-01; reviewed walkthrough; comprehension check: pass (learner produced walrus-operator solution `if (max_score := max(scores)) > min_score` to avoid double `max()` evaluation in the dict comprehension).
- Breakthroughs: Walrus-operator solution (`if (max_score := max(scores)) > min_score`) produced cleanly during surrender comprehension check — converted "comprehensions can't share intermediate values" intuition into idiomatic single-pass form. Exception chaining with `from e` preserves root cause `ValueError` under domain-level `BadRowError`, verified empirically in goal demo.
- Notes: Theory complete — all 5 sections cleared (Comprehensions/Generators, Iteration with for/enumerate/zip, Exceptions/try/except/else/finally + chaining, Context Managers and with, pathlib/json/csv). Exercise 1 cleared via surrender after 4-rung hint ladder did not unblock the comprehension AC; walkthrough comprehension check passed (walrus operator). Exercise 2 cleared on resubmit after AC3 fixture-shadow violation called out (test had used `tmp_path = Path("data")` instead of injecting the fixture). Goal verified empirically end-to-end (filter+group, JSON write, missing-file, bad-row chain).

### Day 5 - [Async/Await, Coroutines, asyncio](./days/day-05-async-asyncio.md)
- Status: done
- Tasks:
  - [x] Theory: async/await, event loop, asyncio.gather/create_task, httpx async, GIL/concurrency vs parallelism
  - [x] Exercise 1: Concurrent fetch with httpx + gather
  - [x] Exercise 2: Sequential vs concurrent timing
  - [x] Measurable goal verification
- Completed: 2026-05-03
- Time spent: ~multi-session over 2026-05-02 → 2026-05-03
- Measurable goal met: yes — fetch_all over 5 URLs returns [200,204,301,404,500]; timing_demo prints concurrent 2.904s vs sequential 7.185s (2.47× speedup, well above 2× threshold); concurrency-vs-parallelism explanation hit both Python-specific anchors (cooperative yielding at await on one thread; separate processes for multi-core parallelism).
- Struggles: Exercise 1 first submit had `resp.status_cod` typo causing AttributeError; fixed immediately on callout. Goal explanation needed two retries — first attempt invoked GIL as the *enabler* of asyncio concurrency (it isn't) and equated parallelism to "multiple threads" (wrong in CPython due to GIL); second attempt pasted the same sentence twice. Third attempt correctly anchored both halves to Python's actual runtime model.
- Breakthroughs: Empirical 2.47× speedup made the asyncio overlap-the-waits intuition concrete, not just theoretical. Final goal answer correctly named the cooperative-yield mechanism instead of hand-waving at "multiple tasks at once".
- Notes: Style nit left in fetch_all_sequentially — annotation says list[int] but function omits `return rtValue`. Non-blocking; flagged for next touch. Phase 1 (Python Foundations) complete; Day 6 begins Phase 2 (FastAPI).

### Day 6 - [HTTP/REST Refresher and First FastAPI App](./days/day-06-fastapi-first-app.md)
- Status: done
- Tasks:
  - [x] Theory: HTTP methods/status/REST, ASGI vs WSGI, uvicorn, FastAPI quickstart, OpenAPI/Swagger
  - [x] Exercise 1: Hello FastAPI with /health
  - [x] Exercise 2: /version endpoint
  - [x] Measurable goal verification
- Completed: 2026-05-04
- Time spent: ~multi-session 2026-05-03 → 2026-05-04
- Measurable goal met: yes — uvicorn-served /health returns {"status":"ok","now":"<iso8601 UTC>"} verified directly and via Swagger Try-it-out; /docs lists /health and /version.
- Struggles: Exercise 1 took 3 rounds — round 1 omitted the `now` field entirely (response was {"status":"okkkkkk"} after using the literal as a --reload smoke test); round 2 collapsed two keys into one ({"status": "<iso8601>"}, timestamp written into status value instead of a separate `now` key); round 3 clean. Theory section "ASGI vs WSGI + uvicorn" "why" was shallow first try ("it's a FastAPI feature") and conflated --reload as the cause of the docs auto-update.
- Breakthroughs: Reload-test trick was a sharp piece of empirical reasoning — used the literal mutation ("ok" → "okkkkkk") as proof that --reload picked up code changes round-trip. Exercise 2 clean first submit: dynamic sys.version_info join + hoisted APP_VERSION constant landed without nudge, suggesting the AC traps from Exercise 1's three-rounds round actually transferred.
- Notes: Theory umbrella complete (5 sections). Day 6 goal MET. Phase 2 (FastAPI) underway.

### Day 7 - [Path/Query/Body Params and Pydantic Models](./days/day-07-pydantic-models.md)
- Status: done
- Tasks:
  - [x] Theory: FastAPI params, Pydantic v2 + Field constraints, request vs response models, 422 vs 400
  - [x] Exercise 1: POST /scores with ScoreIn/ScoreOut
  - [x] Exercise 2: GET /scores/{id} with path + query params
  - [x] Measurable goal verification
- Completed: 2026-05-05
- Time spent: ~multi-session 2026-05-04 → 2026-05-05
- Measurable goal met: yes — POST /scores accepts ScoreIn, returns ScoreOut with 201, rejects bad input with 422. Empirically verified all 4 cases: happy=201 with full body, value=-5 → 422 with type=greater_than_equal+loc=[body,value], player_name="" → 422 with type=string_too_short+loc=[body,player_name], both bad → both errors in one response (Pydantic validates all fields, not first-fail-and-bail).
- Struggles: Exercise 2 round 1 had two bugs: query string baked into decorator path string ("/scores/{score_id}?include_meta=false") which breaks URL matching; and response_model_exclude_none=True declared without a response_model, so the kwarg had no filter pipeline to apply to and meta:null leaked through. Both fixed cleanly on round 2 by adding GetScoreOut(meta: dict|None=None) + cleaning the path. Section 3 Q2 (theory) initially answered "extra keys pass through" — needed pointer back to the "extra fields are dropped" paragraph; corrected on retry. Section 4 Q3 picked 409 for banned-player; teacher refined to 403 as more conventional (409 is for state conflicts).
- Breakthroughs: Clean grasp of Pydantic's "validate everything, report all failures at once" mechanism — observed via the both-fields-bad case yielding two errors in one response. Exercise 1 clean first submit including the response_model + dict-return coercion pattern. Status_code=201 vs 200 distinction caught via direct empirical observation.
- Notes: Style nits unchanged from Day 6: split datetime imports (`from datetime import timezone` + `from datetime import datetime`) — non-blocking. Returning dict vs constructing ScoreOut(...) works due to response_model coercion but loses write-time type safety; learner chose dict-return pattern consistently.

### Day 8 - [Dependency Injection, Middleware, Project Structure](./days/day-08-di-middleware-routers.md)
- Status: done
- Tasks:
  - [x] Theory: Depends, APIRouter, middleware, project layout, lifespan events
  - [x] Exercise 1: Refactor into routers
  - [x] Exercise 2: request_id dependency + logging middleware
  - [x] Measurable goal verification
- Completed: 2026-05-07
- Time spent: ~multi-session 2026-05-05 → 2026-05-07
- Measurable goal met: yes — app refactored into app/routers/scores.py + app/schemas/scores.py (Ex1); request_id dep wired via middleware-generates / request.state-stash / Depends-in-signature pattern (Ex2); structured log line `method=... path=... status=... duration_ms=... request_id=...` printed for every request including 404s. Empirically verified: GET /health → 200 with distinct request_id per call, POST /scores → 201 with score id (uuid4, distinct from request id), bad POST → 422 still middleware-logged, GET /nonexistent → 404 still middleware-logged.
- Struggles: Exercise 1 needed 3 rounds — round 1 forgot to actually create app/routers/scores.py (only edited main.py); rounds 2/3 chased import-path bugs (`from routers ...` vs `from app.routers ...`) before app booted. Exercise 2 needed 5 rounds — persistent confusion between `Depends` as a signature-time marker vs a value-producing call: round 1 put `Depends(request_id)` in middleware body, round 2 same plus `from datetime import time` shadowing the time module, round 3 stored Depends sentinel on request.state, round 4 wired middleware-generates pattern correctly for /health BUT regressed Day 7's POST /scores by replacing `uuid4()` with `Depends(request_id)` in the response dict (500 ResponseValidationError), round 5 still mis-routed by using request_id as score id ("score_id parsed from URL" — wrong endpoint, POST has no URL id), round 6 clean. Conceptual: score id (persistent resource id, server-generated via uuid4()) vs request id (ephemeral per-HTTP id, middleware-generated for logging) repeatedly conflated.
- Breakthroughs: Theory section 1 closure-vs-module-scope question (call_count) landed cleanly after one hint connecting back to Day 2 mutable-default mechanism. Section 3 middleware perf_counter-vs-time hazard nailed both real-world mechanisms unprompted (NTP correction + hypervisor pause/migrate). Section 4 schema-migration-site framing for project layout produced concretely in own words after rejection of verbatim-quote attempt. Final Exercise 2 round empirically demonstrated the pattern fully: middleware fires for every request (including 404), single structured log line, distinct request id per call, score id distinct from request id.
- Notes: Style nits left in main.py: double-space `from fastapi import  Depends, FastAPI` (cosmetic). Phase 2 (FastAPI) on track; Day 9 begins SQLAlchemy + Alembic.

### Day 9 - [SQLAlchemy 2.0 Async + Alembic Migrations](./days/day-09-sqlalchemy-alembic.md)
- Status: done
- Tasks:
  - [x] Theory: SQLAlchemy 2.0 ORM (DeclarativeBase), async engine/AsyncSession, Alembic, ORM + SQLite-first rationale
  - [x] Exercise 1: Define User and migrate
  - [x] Exercise 2: Add ScoreEntry with foreign key
  - [x] Measurable goal verification
- Completed: 2026-05-11
- Time spent: ~multi-session 2026-05-09 → 2026-05-11
- Measurable goal met: yes — User ORM model + Alembic migration a578eee2a47e applied to dev.db; ScoreEntry model + migration c8f29f2bd6ab chained on top with FK CASCADE; both schemas empirically verified via `sqlite3 .schema`; `alembic current` confirms head, downgrade/upgrade round-trip clean.
- Struggles: Exercise 1 — `from db.base import Base` (missing app prefix); learner self-fixed after teacher explained sys.path resolution + absolute vs relative imports. Latent `datetime.UTC` class-vs-module bug surfaced in code review (flagged for fix before Day 11). Exercise 2 — three layered traps: (a) forgot ScoreEntry import in app/db/base.py → autogenerate emitted empty migration (didn't apply, deleted file); (b) `ondelete="CASCADE"` placed on mapped_column instead of inside ForeignKey(...) → TypeError on dialect-kwarg validator; (c) leftover empty migration blocked re-autogenerate with "Target database is not up to date" until deleted.
- Breakthroughs: Design-thinking on CASCADE matured under three real-world scenarios — learner correctly identified that hard-delete + CASCADE is wrong for leaderboards (loses tournament history, cheater audit trail, complaint investigation) and switched to SET NULL as the production-correct choice; today's exercise still uses CASCADE per AC. `func.now()` selected over `text("CURRENT_TIMESTAMP")` for portability ahead of Day 10's Postgres swap — empirically validated when SQLite compiled it to `DEFAULT (CURRENT_TIMESTAMP)`. `alembic current` without `(head)` suffix recognized as the signal "DB is behind head" during downgrade drill.
- Notes: Theory complete (5 sections). Two migrations in alembic/versions/ both applied: a578eee2a47e (users), c8f29f2bd6ab (score_entries). Downgrade -1 + upgrade head round-trip verified. Carry-over to Day 11: fix `datetime.UTC` → `datetime.now(UTC)` in app/models/user.py before first INSERT.

### Day 10 - [PostgreSQL via Docker, Connect from FastAPI](./days/day-10-postgres-docker.md)
- Status: done
- Tasks:
  - [x] Theory: Why PostgreSQL for game backend, Docker basics (image/container/volume), postgres container, asyncpg DSN
  - [x] Exercise 1: Run PG and migrate
  - [x] Exercise 2: GET /users/{id}
  - [x] Measurable goal verification
- Completed: 2026-05-16
- Time spent: ~multi-session 2026-05-14 → 2026-05-16
- Measurable goal met: yes — PG 16 in Docker, both Day 9 migrations applied via env-var DSN, `GET /users/{id}` returns real row (id=10, firebase_uid=adbdefa, display_name=Alice, created_at iso8601 UTC) shaped by `UserOut`; unknown id → 404 `{"detail":"User not found"}`; volume-persistence Self-Check passes (same row + same created_at survive `docker stop && docker start`).
- Struggles: Section 4 Q2 (ConnectionRefused while `docker ps` shows running) — first attempt "port 5432 already in use" (would fail `docker run` startup, not produce running-but-unreachable); corrected to `-p` mis-map/omission. Ex1 plan-phase Q4 (volume test) initially `stop`/`start` with no before/after queries; corrected to 3-step write+restart+read. Ex1 execution gaps self-fixed: (a) `ModuleNotFoundError: asyncpg` → pip install + freeze; (b) `InvalidCatalogNameError: database "game"` → switched DSN to default `postgres` DB. Ex1 AC1 FAIL first submit — hard-coded DSN in alembic/env.py; corrected on resubmit. Ex2 first submit had three bugs: (1) FATAL — `lifespan` async-cm defined but never wired to `FastAPI()`, so `app.state.SessionLocal` would AttributeError on first request; (2) `response_model=UserOut` placed in function signature instead of `@router.get(..., response_model=UserOut)` decorator arg, breaking the serialization contract; (3) imports used bare `from db.session import …` while `main.py` imports the router via `from app.routers import users` (package-prefixed) — CWD-dependent accident. All three cleanly fixed on resubmit.
- Breakthroughs: Section 3 volume-reuse mechanic landed first try. Section 4 Q1 driver-tag fix immediate (`postgresql://` → `postgresql+asyncpg://`). Ex1 AC3 + Day 10 Self-Check both empirically proven end-to-end — same row returned across container restart, demonstrating the volume claim translates to operational reality AND that the lifespan engine recreation works on a fresh app boot. Ex2 resubmit produced the canonical FastAPI shape: lifespan engine + session_factory created ONCE, per-request `AsyncSession` via `Depends(get_session)` with async-context-managed cleanup, `select().where()` + `scalar_one_or_none()` for the SQLA 2.0 fetch shape.
- Notes: Theory complete — 4/4 sections. Exercise 1 cleared. Exercise 2 cleared on resubmit. Day 10 Self-Check passed: `docker stop gamepg && docker start gamepg`, re-curl `/users/10` returns identical row + identical `created_at` timestamp. Style nit carried to Day 11: `app.state.engine.dispose()` in main.py lifespan is a coroutine — should be `await app.state.engine.dispose()` (currently emits RuntimeWarning at shutdown, non-fatal). Day 10 closes Phase 2's persistence beachhead — repository pattern + 409 mapping is next on Day 11.

### Day 11 - [User CRUD and Repository Pattern](./days/day-11-user-crud-repository.md)
- Status: in-progress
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
- 2026-05-17: Skill rule added (Principle 6.4): every day file MUST carry a `## Best Practices` section between Theory and Exercises (3-5 senior-staff bullets on usual approaches, workflows, and pitfalls). Delivered inline by the teacher between Theory tick and first Exercise; NOT graded; no checkbox. New log action `best-practices-delivered`. Pilot applied to Day 11 only; Days 1-10 retroactively missing (acceptable since cleared); Days 12-30 will be filled lazily before each is delivered.
- 2026-05-18: Bulk-backfilled `## Best Practices` sections to Days 1-10 and Days 12-30 (29 files) — learner request to front-load instead of lazy-fill. Each section follows the Day 11 pilot template (senior-staff blockquote intro + 5 topic-tailored bullets). Day 11 unchanged (already present). Last session pointer not advanced; Current day still 11.
