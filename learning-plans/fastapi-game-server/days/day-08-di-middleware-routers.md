# Day 08 — Dependency Injection, Middleware, Project Structure

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 07 — Pydantic Models](./day-07-pydantic-models.md) · Next: [Day 09 — SQLAlchemy 2.0 Async + Alembic](./day-09-sqlalchemy-alembic.md)

**Phase:** 2 — FastAPI & Backend Core

**Measurable goal:** Refactor the app into routers (`app/routers/scores.py`), wire a dependency that injects a request-scoped `request_id`, and add a middleware that logs request method, path, status, latency.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### FastAPI Dependencies (`Depends`)

Dependency Injection in FastAPI looks unfamiliar at first because there is no container, no `services.AddScoped<T>()`, no `[Inject]` attribute. Instead, you write a plain function that returns whatever the endpoint needs, and you "ask for" it by writing `param = Depends(that_function)` in the endpoint signature. FastAPI calls the function before the endpoint, passes its return value in, and (if it's a generator) runs the cleanup after.

In Unity terms, think of it as a per-request `[Inject]` that resolves by *calling a factory function* rather than looking up a registered type. In ASP.NET Core terms, it's roughly `services.AddScoped<T>(factory)` where the factory is just a function and the lifetime is "this request".

```python
from fastapi import Depends, FastAPI
from uuid import uuid4

app = FastAPI()

def request_id() -> str:
    return uuid4().hex

@app.get("/ping")
def ping(rid: str = Depends(request_id)):
    return {"request_id": rid}
```

Two things make this powerful: (1) dependencies can themselves declare dependencies, so you build small reusable pieces and FastAPI resolves the graph; (2) a dependency that uses `yield` is a *resource* — code before `yield` is setup, code after is teardown, and FastAPI guarantees teardown runs even if the endpoint raised. That's how DB sessions get opened and closed automatically.

The one practical fact for today: `Depends(thing)` runs `thing()` per request and substitutes the result. No registration, no container, no attribute soup.

*Reference: <https://fastapi.tiangolo.com/tutorial/dependencies/>*

### `APIRouter` and Including Routers

`@app.get(...)` works fine for a 5-route demo, but a real backend grows to hundreds of routes. You don't want all of them on one `app` object in one `main.py`. The fix is `APIRouter` — a mini-FastAPI that collects routes, then gets *mounted* on the main app at startup. Closest analogy: ASP.NET Core's `MapGroup("/scores")` plus an extension method that adds endpoints to that group.

```python
# app/routers/scores.py
from fastapi import APIRouter

router = APIRouter(prefix="/scores", tags=["scores"])

@router.get("/{score_id}")
def get_score(score_id: int):
    return {"id": score_id}

# app/main.py
from fastapi import FastAPI
from app.routers import scores

app = FastAPI()
app.include_router(scores.router)
```

`prefix="/scores"` means every route in the router is automatically rooted there — `@router.get("/{score_id}")` becomes `GET /scores/{score_id}`. `tags=["scores"]` groups them together in the auto-generated Swagger UI. You can also pass shared dependencies (`dependencies=[Depends(...)]`) at the router level — useful for "every route in this router needs auth".

The one practical fact for today: one router per feature folder, mounted in `main.py`. `main.py` should end up tiny — it's a wiring file.

*Reference: <https://fastapi.tiangolo.com/tutorial/bigger-applications/>*

### Middleware (`@app.middleware("http")`)

Middleware is code that runs *around* every request: it sees the request before your endpoint, sees the response after, and can modify either. The classic uses are logging, request IDs, timing, CORS, error formatting. In ASP.NET Core this is the `app.Use(next => async context => { ... })` pipeline; in Unity it would be a global pre/post hook on every coroutine.

FastAPI's simplest form is a function decorated with `@app.middleware("http")` that takes the request and a `call_next` callable:

```python
import time, logging
from fastapi import FastAPI, Request

app = FastAPI()
log = logging.getLogger("api")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)               # run the endpoint
    duration_ms = (time.perf_counter() - started) * 1000
    log.info(
        "method=%s path=%s status=%d duration_ms=%.1f",
        request.method, request.url.path, response.status_code, duration_ms,
    )
    return response
```

Note `time.perf_counter()` — a monotonic high-resolution timer suitable for measuring durations. Don't use `time.time()` for this; it can jump backwards if the system clock is adjusted.

Middleware runs for *every* request, including 404s and unhandled errors (it sees the synthesised 500 response). That's exactly what you want for logging.

The one practical fact for today: one middleware, one concern. Don't pile auth + logging + rate-limiting into one function — chain separate middlewares.

*Reference: <https://fastapi.tiangolo.com/tutorial/middleware/>*

### Recommended Project Layout

By the end of Day 12 your project will have ~10 modules. A common layout that scales without surprises:

```
game-backend/
├── app/
│   ├── __init__.py
│   ├── main.py             # FastAPI() + include_router calls + lifespan
│   ├── deps.py             # shared dependency functions (request_id, get_session, ...)
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── scores.py
│   │   └── users.py
│   ├── schemas/            # Pydantic request/response models
│   │   └── score.py
│   ├── repos/              # DB access — added Day 11
│   │   └── users.py
│   ├── db/                 # engine, session, Base — added Day 09
│   │   └── base.py
│   └── core/               # config, logging, security
│       └── config.py
├── tests/
├── alembic/                # migrations — added Day 09
├── requirements.txt
└── alembic.ini
```

The principle is *one concern per folder*: routers handle HTTP, schemas handle shape, repos handle SQL, db holds the engine. A new feature touches one or two folders, not seven. This is identical in spirit to a layered C# solution (`Web` / `Application` / `Domain` / `Infrastructure`) — just flatter and Pythonic.

The one practical fact for today: create the folders empty if you have to. Don't put DB code in routers, even temporarily.

*Reference: <https://fastapi.tiangolo.com/tutorial/bigger-applications/>*

### Lifespan Events

Some things only need to happen *once*: open the DB engine, connect to Redis, load a config, register Prometheus metrics. The matching teardowns happen once at shutdown: close the engine, drain in-flight tasks. FastAPI gives you a single hook for both — the `lifespan` async context manager — replacing the older `@app.on_event("startup")` / `@app.on_event("shutdown")` decorators (still works, deprecated, don't write new code with them).

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- startup ---
    print("opening engine")
    app.state.engine = create_async_engine(DATABASE_URL)
    yield
    # --- shutdown ---
    print("closing engine")
    await app.state.engine.dispose()

app = FastAPI(lifespan=lifespan)
```

`app.state` is a free-form namespace where you stash app-wide singletons. Anything you create here, dependencies can read via `request.app.state.engine`. This is the FastAPI equivalent of registering a singleton in ASP.NET Core's DI container.

The one practical fact for today: open expensive resources in `lifespan`, dispose on the way out. Never open a DB engine inside an endpoint.

*Reference: <https://fastapi.tiangolo.com/advanced/events/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually structure FastAPI apps in real backend services — not a second teaching pass on the theory above.

- **`main.py` is a wiring file — `FastAPI()`, `include_router(...)`, `lifespan`, and nothing else.** When a third route's worth of business logic creeps into `main.py`, refactor it out the same day. Big `main.py` files are the leading indicator of "this codebase is becoming hard to navigate".
- **One router per feature folder, one feature per router.** `routers/scores.py` owns `/scores`; `routers/users.py` owns `/users`. Cross-cutting concerns (auth, request ID) move into shared dependencies, not into the router's own decorator stack.
- **Open expensive resources (DB engine, Redis client, HTTP client) in `lifespan`, never inside endpoints or module top-level.** Module-level construction runs at import time — before logging or config is wired — and leaks connections across worker restarts. `lifespan` gives you a deterministic open/close pair the framework actually awaits.
- **`Depends` is the only DI you need — don't build a container.** People come from Spring/.NET and want to register interfaces; resist. A `def get_session() -> AsyncSession` function with a `yield` is the entire pattern. Overriding it in tests via `app.dependency_overrides` is the test seam, no extra plumbing required.
- **One concern per middleware, and use `time.perf_counter()` for any duration.** Don't bolt auth + logging + CORS into one custom middleware — chain three. `time.time()` is wall-clock and can jump; `perf_counter` is monotonic. Mixing them is the source of "negative latency" log entries that confuse everyone.

## Exercises

### 1. Reproduce — Routers
- **Task:** Move score endpoints into `app/routers/scores.py` using `APIRouter(prefix="/scores", tags=["scores"])`. Mount it from `app/main.py`.
- **Definition of Done:** All previous score endpoints still work; in Swagger they appear under the "scores" tag group.
- **Acceptance Criteria:**
  - [ ] No score logic remains in `app/main.py`.
  - [ ] Endpoint URLs are unchanged from Day 7.
  - [ ] `/health` and `/version` remain in `main.py` or in their own `app/routers/system.py`.

### 2. Reapply — Request ID dependency + logging middleware
- **Task:** Add `app/deps.py` with `def request_id() -> str` returning a UUID4. Inject it into one endpoint and include it in the response. Add a middleware logging `method path status duration_ms request_id`.
- **Definition of Done:** Hitting the endpoint logs a line with all five fields.
- **Acceptance Criteria:**
  - [ ] Dependency uses `Depends(request_id)`.
  - [ ] Middleware uses `time.perf_counter()` for latency.
  - [ ] Log line is one structured line (key=value or JSON), not multiple lines.

## Self-Check

- Hit a 404 path. The middleware should still log it with status 404.
