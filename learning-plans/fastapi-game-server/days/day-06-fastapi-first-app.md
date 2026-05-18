# Day 06 — HTTP/REST Refresher and First FastAPI App

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 05 — Async/Await, Coroutines, asyncio](./day-05-async-asyncio.md) · Next: [Day 07 — Path/Query/Body Params and Pydantic Models](./day-07-pydantic-models.md)

**Phase:** 2 — FastAPI & Backend Core (Phase 2 starts here)

**Measurable goal:** Run a FastAPI app via uvicorn that exposes `GET /health` returning `{"status": "ok", "now": "<iso8601>"}` and visit `/docs` to see the auto-generated Swagger UI.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### HTTP Methods, Status Codes, and Bodies

Every HTTP exchange is one *request* and one *response*, both with the same shape: a start line, headers, a blank line, an optional body. The request's start line names a *method* and a *path*; the response's start line carries a *status code*. As a Unity client developer you have called these from `UnityWebRequest`; today you flip to the server side.

The methods you'll use:
- `GET` — read. No body. Should be safe (no side effects) and idempotent.
- `POST` — create or "do an action". Body carries data. Not idempotent — calling twice creates two things.
- `PUT` — replace at a known URL. Body is the full new resource. Idempotent (PUT twice = same state as PUT once).
- `PATCH` — partial update. Body carries only the changed fields.
- `DELETE` — remove. Idempotent.

Status codes are grouped by first digit:
- `2xx` success — `200 OK` (request handled, body is the result), `201 Created` (with `Location:` header pointing to the new thing), `204 No Content` (success, no body).
- `3xx` redirect — `301`/`302`/`307`/`308`. You won't write many of these.
- `4xx` client error — `400 Bad Request` (your input was malformed), `401 Unauthorized` (no/invalid auth), `403 Forbidden` (auth OK but not allowed), `404 Not Found`, `409 Conflict` (used heavily for our save-game versioning later), `422 Unprocessable Entity` (FastAPI's default for validation errors), `429 Too Many Requests`.
- `5xx` server error — `500 Internal Server Error` (your bug), `502/503/504` (upstream/availability).

Headers carry metadata: `Content-Type: application/json`, `Authorization: Bearer ...`, `If-Match: "etag"`. The body is bytes — usually JSON for an API, sometimes form data, sometimes binary.

The one practical fact for today: an API endpoint = `(method, path)` pair. Pick the right method and the right `2xx`/`4xx` status; everything else is body and headers.

*Reference: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview>*

### REST Resource Thinking

REST is a style for organising HTTP APIs around *resources* (nouns) instead of remote procedure calls (verbs). The URL identifies the thing; the HTTP method identifies the operation. So instead of `POST /createPlayer` and `POST /getPlayer`, you have:

```
GET    /players          → list players
POST   /players          → create a player; body has the new fields
GET    /players/42       → fetch player 42
PUT    /players/42       → replace player 42 entirely
PATCH  /players/42       → partial update of player 42
DELETE /players/42       → delete player 42
```

Resources are usually plural nouns. Nesting expresses parent-child: `GET /players/42/scores` lists scores belonging to player 42. Query parameters filter or paginate: `GET /players?level=10&limit=20`.

This isn't dogma — pure REST is rare in the wild and we'll bend rules where it improves clarity. But the resource-oriented mindset cleans up most CRUD APIs: when you find yourself wanting `POST /updatePlayerLevel`, that is usually a sign you should `PATCH /players/{id}` with a body.

The one practical fact for today: model URLs as nouns, methods as verbs; do not put verbs in URLs unless you have a reason.

*Reference: <https://restfulapi.net/>*

### ASGI vs WSGI; uvicorn

WSGI (Web Server Gateway Interface) is the Python sync web standard from 2003 — the contract between a web server (gunicorn, mod_wsgi) and a sync framework (Flask, Django classic). One request → one synchronous Python callable → one response. It cannot express async, websockets, or streaming cleanly.

ASGI (Asynchronous Server Gateway Interface) is the modern replacement. It defines an async callable contract that supports HTTP, websockets, and long-lived connections, and lets the server hand requests to async handlers. FastAPI, Starlette, Django (3.1+ async views) all speak ASGI.

*uvicorn* is the ASGI server we'll use. It runs an event loop, accepts incoming HTTP/websocket connections, parses them into ASGI messages, and hands them to your FastAPI app — and takes the response back out. You launch it from the command line:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

`app.main:app` is `module:variable` — "import `app.main` and use its `app` attribute as the ASGI application". `--reload` watches the filesystem and restarts the server when source files change (dev only — never use in production). uvicorn's job is purely the protocol/server layer; FastAPI handles routing, validation, and your business logic.

The one practical fact for today: ASGI = async-aware web protocol; uvicorn = the server that speaks it; FastAPI = the framework that runs on top.

*Reference: <https://asgi.readthedocs.io/en/latest/>*

### FastAPI Quickstart

A minimal FastAPI app is genuinely four lines plus the launch command:

```python
# app/main.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}
```

`app = FastAPI()` builds the application object — think of it as the central router. The decorator `@app.get("/health")` registers the function below as the handler for `GET /health`. The function returns a Python `dict`; FastAPI serialises it to JSON automatically and sets `Content-Type: application/json`. The `async def` form means uvicorn will `await` it, which is what you want for any handler that does IO.

Path parameters and query parameters arrive as ordinary function arguments, type-annotated:

```python
@app.get("/players/{player_id}")
async def get_player(player_id: int, include_scores: bool = False):
    ...
```

`player_id: int` reads the `{player_id}` segment from the URL and converts it; if the value isn't an int, FastAPI returns `422` automatically. `include_scores: bool = False` becomes a query string parameter `?include_scores=true` because it's not in the path. The default makes it optional.

Run it with `uvicorn app.main:app --reload` and visit `http://127.0.0.1:8000/health`. That's the whole loop.

The one practical fact for today: a handler is `async def` plus `@app.<method>("/path")`; type-annotated parameters become path/query params with automatic validation.

*Reference: <https://fastapi.tiangolo.com/tutorial/first-steps/>*

### Auto-generated OpenAPI / Swagger

OpenAPI is a JSON/YAML specification that describes an HTTP API: every path, method, parameter, schema, and response shape. From an OpenAPI doc you can generate client SDKs, mock servers, and interactive docs.

FastAPI generates an OpenAPI spec **automatically** from the type hints on your handlers. You don't write any OpenAPI YAML by hand. Visit two URLs while the server is running:

- `http://127.0.0.1:8000/openapi.json` — the raw spec, machine-readable. This is what you'd feed into a code generator.
- `http://127.0.0.1:8000/docs` — Swagger UI, an interactive HTML page that lets you click any endpoint, fill in parameters, and "Try it out" with real requests. Updates live as you reload the app.
- `http://127.0.0.1:8000/redoc` — alternative ReDoc rendering of the same spec, more reference-style.

This means: every type hint and Pydantic model you write becomes documented for free. Your "request body must have field X of type int" is enforced *and* documented from one source of truth. Compare to ASP.NET Core's Swashbuckle / Swagger generation — same idea, but FastAPI bakes it in instead of bolting it on.

The one practical fact for today: open `/docs` in the browser to test endpoints and to confirm your type hints are flowing through into the schema correctly.

*Reference: <https://fastapi.tiangolo.com/tutorial/metadata/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run FastAPI app bootstrapping in real backend services — not a second teaching pass on the theory above.

- **Every handler is `async def` by default, even if today's body is "return a dict".** Mixing sync and async handlers in one app works, but the first time you add a DB call to a "trivial" sync handler you'll forget to flip it and block the loop. Stay async-only and the trap never opens.
- **Pick the right method/status pair every time — `POST` returns 201, `DELETE` returns 204, `GET` never has a body.** REST is a style, not religion, but the conventions are how every client SDK, every cache, and every reviewer reads your API. Bending them needs a written reason.
- **`/docs` is your contract, not a debugging toy — read it after every change.** If the schema in `/docs` doesn't match what you intended, the type hint is wrong (and the client SDK that's generated from it will be wrong too). Treat the OpenAPI render as the source of truth the moment it diverges from your mental model.
- **Run `uvicorn ... --reload` in dev only; production gets a process manager and a fixed worker count.** Auto-reload watches the filesystem, double-loads modules, and lies about real start times. Production is `uvicorn` (or `gunicorn -k uvicorn.workers.UvicornWorker`) with no `--reload`, behind a real reverse proxy.
- **Use the `app/main.py` + `app = FastAPI()` convention; don't hide the app object behind a factory unless tests need it.** Most factory patterns from Flask habits don't translate — FastAPI's `lifespan` already handles startup ordering. Save the factory for the day you genuinely need multiple `app` instances per process.

## Exercises

### 1. Reproduce — Hello FastAPI
- **Task:** `pip install fastapi uvicorn[standard]`. Create `app/main.py` with `app = FastAPI()` and `GET /health`. Run with `uvicorn app.main:app --reload`.
- **Definition of Done:** Visiting `http://127.0.0.1:8000/health` returns the JSON; `http://127.0.0.1:8000/docs` shows Swagger.
- **Acceptance Criteria:**
  - [ ] Endpoint declared with `async def`.
  - [ ] Response includes a real ISO-8601 UTC timestamp (use `datetime.now(timezone.utc).isoformat()`).
  - [ ] `--reload` causes a code change to be picked up without restart.

### 2. Reapply — Add /version endpoint
- **Task:** Add `GET /version` returning `{"version": "0.1.0", "python": "<sys.version_info major.minor.patch>"}`.
- **Definition of Done:** Endpoint returns expected shape; appears in Swagger.
- **Acceptance Criteria:**
  - [ ] Reads python version dynamically.
  - [ ] No hard-coded version string in response handler (define a constant at module top).

## Self-Check

- Open `/docs`. You should be able to "Try it out" both endpoints and see real responses.
