# Day 13 — Pytest + httpx Async Client for API Testing

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 12 — Review and Apply: Mini Blog API](./day-12-review-blog-api.md) · Next: [Day 14 — Firebase Auth Setup and Admin SDK](./day-14-firebase-auth-setup.md)

**Phase:** 2 — FastAPI & Backend Core (Phase 2 wraps up here)

**Measurable goal:** Run a test suite that spins up the app in-process and tests `/users` endpoints end-to-end against a temp SQLite DB, with no real PG involved during tests.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### `httpx.AsyncClient` Against an ASGI App

When you test a Unity HTTP client, you usually point it at a real server bound to `localhost:8000` and let TCP do the talking. That works, but it's slow, flaky (port conflicts, server startup races), and forces every test process to also be a server process. Python's web ecosystem has a much nicer trick: instead of going through TCP, route the HTTP request directly into the app's ASGI callable in-process. The request never touches a socket.

`httpx` is Python's modern HTTP client (think `HttpClient` in .NET, but async-first). It has an `AsyncClient` that normally talks to real URLs. Swap its transport for `ASGITransport(app=app)` and the client will hand each request straight to your FastAPI app object — same code path uvicorn would invoke, just no network in between.

```python
import httpx
from app.main import app

async with httpx.AsyncClient(
    transport=httpx.ASGITransport(app=app),
    base_url="http://test",
) as client:
    response = await client.get("/users/1")
    assert response.status_code == 200
```

`base_url` is a stub — there is no server at `http://test`, but the URL must parse. The `async with` ensures the transport's resources (including any startup/shutdown hooks if you wire `LifespanManager`) get cleaned up.

The one practical fact for today: `ASGITransport(app=app)` lets you call your FastAPI endpoints from a test without ever starting uvicorn. No ports, no race, no flake.

*Reference: <https://www.python-httpx.org/async/#calling-into-python-web-apps>*

### `pytest-asyncio` for Async Tests

Pytest, by default, only runs synchronous functions. If you write `async def test_something():` and run pytest, it will warn "coroutine was never awaited" and skip it — it just *called* the function (which returns a coroutine object) and threw the result away.

`pytest-asyncio` is the plugin that teaches pytest how to drive coroutines. Install it (`pip install pytest-asyncio`), set the mode to `auto` in your config, and any `async def test_*` function gets executed inside an event loop automatically.

```ini
# pytest.ini  (or pyproject.toml [tool.pytest.ini_options])
[pytest]
asyncio_mode = auto
```

```python
async def test_health():
    async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        r = await c.get("/health")
        assert r.status_code == 200
```

In `auto` mode, every async test and async fixture is wrapped in an event loop with no extra decorator. The other mode is `strict`, which requires an `@pytest.mark.asyncio` marker on each test — louder but more explicit. Pick `auto` for a clean codebase like ours.

The one practical fact for today: without `pytest-asyncio` (and `asyncio_mode = auto`), your `async def test_…` functions silently do not run. Confirm tests actually execute by counting them in the pytest output.

*Reference: <https://pytest-asyncio.readthedocs.io/>*

### Pytest Fixtures with `yield` and `scope`

A *fixture* is pytest's dependency-injection primitive. It is a function decorated with `@pytest.fixture` that returns (or yields) a value, and any test that names that fixture in its parameter list gets the value injected. Coming from xUnit, fixtures replace `[ClassInitialize]` / `[TestInitialize]` / constructors / `IDisposable` — one mechanism does setup, teardown, and sharing.

```python
import pytest

@pytest.fixture
def temp_db_path(tmp_path):
    db_file = tmp_path / "test.db"
    yield str(db_file)          # everything BEFORE yield is setup
    db_file.unlink(missing_ok=True)   # everything AFTER is teardown

def test_uses_db(temp_db_path):
    # temp_db_path is a string path; file is fresh
    ...
```

The `yield` form is the killer feature: setup runs, the test runs with the yielded value, then control returns to your fixture for cleanup — even if the test failed. It is `try/finally` written declaratively.

`scope=` controls reuse. `scope="function"` (default) re-runs the fixture for every test. `scope="session"` runs it once for the whole pytest invocation and shares the result. For a real-PG container you want `session`; for an empty SQLite DB you want `function` so tests can't see each other's writes.

```python
@pytest.fixture(scope="session")
def app_engine():
    engine = create_async_engine("sqlite+aiosqlite:///./test.db")
    yield engine
    asyncio.run(engine.dispose())
```

The one practical fact for today: `yield` splits a fixture into setup/teardown halves; `scope` decides how often the whole thing re-runs.

*Reference: <https://docs.pytest.org/en/stable/how-to/fixtures.html>*

### FastAPI Dependency Overrides for Tests

FastAPI builds endpoint arguments from `Depends(...)` declarations. In production, `Depends(get_db)` returns a real Postgres session; in tests, you want a SQLite session pointing at a temp file — without rewriting the endpoint. FastAPI exposes `app.dependency_overrides`, a dict mapping the original dependency function to a replacement.

```python
from app.main import app
from app.db import get_db

async def get_test_db():
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = get_test_db
# ... run tests ...
app.dependency_overrides.clear()   # restore production behaviour
```

Anywhere your endpoints write `db: AsyncSession = Depends(get_db)`, the framework now injects your test session instead. This is the cleanest way to swap in fakes for: the database, the Firebase verifier (later this phase), Redis, or anything else you wired through DI. No monkey-patching, no globals, no magic.

The override should be installed in a fixture and torn down after. Pair it with the `app` fixture so a test that touches the DB is automatically wired up:

```python
@pytest.fixture
async def client(app_with_test_db):
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app_with_test_db),
        base_url="http://test",
    ) as c:
        yield c
```

The one practical fact for today: `app.dependency_overrides[real_dep] = fake_dep` is how you redirect DI in tests; clear it on teardown.

*Reference: <https://fastapi.tiangolo.com/advanced/testing-dependencies/>*

### Test Isolation: Fresh DB Per Test or Per Session

Two tests sharing a database is a recipe for a 3 a.m. debugging session. Test A inserts user `id=1`, test B asserts `count(users) == 0` and fails when run after A. The fix is *isolation*: each test sees a clean slate.

You have three common shapes, in order of cost:

1. **Fresh DB per test (`scope="function"`).** Cheapest with SQLite-on-disk or `sqlite+aiosqlite:///:memory:`. The fixture creates tables, yields, then drops them. Slowest at 1000+ tests but simplest semantics.
2. **Shared DB, transaction-per-test (`scope="session"` engine, `function` scoped transaction).** Begin a transaction at test start, rollback at end. Very fast. Requires care if your code commits internally.
3. **Shared DB, truncate tables between tests.** Fast on Postgres, fragile if tests forget to truncate something.

For Day 13 use option 1 with SQLite-in-memory or a `tmp_path` SQLite file. It is correct by construction and you do not need real Postgres running for tests to pass. We will graduate to a real Postgres testcontainer later when we test PG-only features (JSONB, advisory locks).

The one practical fact for today: a `function`-scoped fixture that creates and drops tables gives you bulletproof isolation; SQLite is fine for non-PG-specific tests.

*Reference: <https://docs.pytest.org/en/stable/how-to/fixtures.html#fixture-scopes>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run async API tests in real FastAPI services — not a second teaching pass on the theory above.

- **`ASGITransport` over a real `uvicorn` for unit + integration tests; reserve real-server testing for E2E only.** In-process is faster, has no port races, and shares the exact same code path. The only reason to bring up a real server is when you're testing the proxy/HTTPS/uvicorn behaviour itself.
- **`asyncio_mode = auto` in `pyproject.toml` — never sprinkle `@pytest.mark.asyncio` decorators by hand.** "Auto" is correct in every project I've shipped; "strict" just becomes a tax that someone forgets to pay and a test silently no-ops. Set it once at the config level.
- **Override dependencies in fixtures with explicit teardown — `app.dependency_overrides[real] = fake` then `app.dependency_overrides.clear()`.** Forgetting the clear leaks fake state into the next test, which then fails for "no reason". The fixture's `yield` + cleanup pattern is the disciplined version.
- **Fresh schema per test for SQLite, transaction-rollback per test for Postgres — never share rows.** "I'll just truncate" is how order-dependent tests are born. The cost of true isolation (a few ms per test) buys you the ability to run any subset in any order.
- **Tests assert on response status AND on DB state, not one or the other.** A 201 that didn't actually insert a row is a passing-but-broken test. A row that exists but came back as a 500 is the same. Both checks together are the contract.

## Exercises

### 1. Reproduce — First API test
- **Task:** `pip install pytest-asyncio httpx`. Add `tests/conftest.py` with an async client fixture and a temp SQLite DB fixture. Override the DB session dependency in tests. Write `test_create_user_returns_201`.
- **Definition of Done:** `pytest -q` passes against the temp DB without needing PG running.
- **Acceptance Criteria:**
  - [ ] Test does not connect to localhost:5432.
  - [ ] Test asserts response status, response body fields, AND that a row exists in the DB.
  - [ ] Conftest cleans up the temp DB after the test.

### 2. Reapply — Conflict and not-found cases
- **Task:** Add tests for `409 on duplicate firebase_uid`, `404 on missing user`.
- **Definition of Done:** Both tests pass.
- **Acceptance Criteria:**
  - [ ] Each test is independent (no order dependency).
  - [ ] Run with `-p no:cacheprovider --tb=short` and verify isolation.

## Self-Check

- Delete the test DB file mid-run; tests still pass on next run because the fixture recreates it.
