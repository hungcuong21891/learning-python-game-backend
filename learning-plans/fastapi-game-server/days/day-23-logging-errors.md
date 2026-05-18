# Day 23 — Structured Logging, Request IDs, Error Handling

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 22 — Review and Apply: End-to-End Integration Test](./day-22-review-e2e-test.md) · Next: [Day 24 — CORS, Rate Limiting, Body Size, Security Headers](./day-24-cors-rate-limit-headers.md)

**Phase:** 4 — Production Hardening (Phase 4 starts here)

**Measurable goal:** All log lines are JSON. Every request gets a UUID request_id propagated to all logs from that request. Unhandled exceptions return a 500 with the request_id in the body.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Structured (JSON) Logging — structlog or stdlib

In production you do not read logs by eyeballing a console — you ship them to something searchable (Loki, ELK, CloudWatch, Datadog) and grep by field. That only works if every log line is a *structured* record: a JSON object with named fields, not a free-form string. Compare:

```
INFO:    User 42 saved profile in 12ms
```

vs

```json
{"level":"info","msg":"profile saved","user_id":42,"duration_ms":12,"request_id":"a1b2"}
```

The second one lets you query "all logs where `user_id=42` AND `duration_ms>100`" in your log aggregator without parsing the message string. That is the difference between debugging in 2 minutes and debugging in 2 hours.

Two ways to get there in Python:

1. **`structlog`** — a third-party library that exposes a logger you call with keyword arguments (`log.info("profile saved", user_id=42, duration_ms=12)`). Configurable processor pipeline turns the call into a JSON line.
2. **stdlib `logging`** + `python-json-logger` — keep using `logger.info("profile saved", extra={"user_id": 42})` but install a JSON formatter on the root handler.

Both are fine; pick `structlog` if you like the keyword-arg call style, stdlib if you want zero new dependencies and you are comfortable with the `extra={...}` pattern. In Unity terms, this is the equivalent of replacing `Debug.Log("hp=" + hp)` with `Debug.Log(new {hp})` and having every log entry come out as a structured record your tooling can index.

The one practical fact for today: every line emitted by your app must be valid JSON with named fields, not a formatted string.

*Reference: <https://www.structlog.org/en/stable/>*

### contextvars for Per-Request Context

A request hits your FastAPI app, generates a UUID `request_id`, and along the way calls into a service which calls into a repository which logs "user not found". You want that log line to carry the *same* `request_id` so when something blows up in production you can grep all log lines for that one request and see the entire causal chain.

The wrong way: pass `request_id` as a parameter through every function. That pollutes every signature in the codebase.

The right way: store it in a `ContextVar`. `contextvars` is a stdlib module designed for exactly this — values that are scoped to the current logical task (request, coroutine), automatically inherited by sub-tasks, and *not* shared between concurrent tasks. It's like a thread-local in C# (`AsyncLocal<T>`) but works correctly with `asyncio` because each request runs as its own task with its own context copy.

```python
from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# In a middleware, on each request:
request_id_var.set(str(uuid.uuid4()))

# Anywhere downstream — service, repo, logger:
log.info("doing thing", request_id=request_id_var.get())
```

Hook a structlog *processor* (or a stdlib `logging.Filter`) that reads the contextvar and stamps it onto every record automatically — then you don't even pass `request_id` to the logger; it appears on every line for free. After the response is sent, the contextvar is reset (or simply scoped out of existence with the request task).

The one practical fact for today: `contextvars` = AsyncLocal for Python; set once in middleware, read everywhere, no plumbing.

*Reference: <https://docs.python.org/3/library/contextvars.html>*

### FastAPI Exception Handlers

By default, an unhandled exception in a FastAPI route returns a 500 with body `Internal Server Error`. Two problems with that: (1) no `request_id` in the body, so the user reporting the bug cannot give you a handle to grep on; (2) the traceback is *also* missing from your logs unless you wired one up.

FastAPI lets you register a handler for any exception type:

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    rid = request_id_var.get()
    log.exception("unhandled exception", request_id=rid)   # logs full traceback
    return JSONResponse(
        status_code=500,
        content={"error": "internal", "request_id": rid},
    )
```

Two rules: do **not** include the traceback in the response body — that leaks file paths and library versions to attackers. Do log the traceback (`.exception()` does this for you). Always include the `request_id` in the response so a user can paste it into a bug report and you can find the matching log line in seconds.

The other gotcha: handlers for `Exception` (the base class) catch *everything*, including FastAPI's own `HTTPException`. If you let that happen, your 404s and 401s become 500s. Either register a more specific handler for `HTTPException` first, or check `isinstance(exc, HTTPException)` and re-raise. The cleanest pattern is to register the broad handler only for `Exception` and let FastAPI's built-in `HTTPException` handler keep doing its job (FastAPI looks up handlers most-specific-first).

The one practical fact for today: register one handler for `Exception` that logs traceback + returns `{error, request_id}`; never let `HTTPException` get swallowed.

*Reference: <https://fastapi.tiangolo.com/tutorial/handling-errors/#install-custom-exception-handlers>*

### Why Request IDs Save You in Production

The single most useful field on a log line is the `request_id`. Without it, a 500 in production looks like this:

> "User says they got an error around 14:32. There were 12,000 requests in that minute. Find the cause."

With it:

> User: "I got error, request_id `a1b2c3`."
> You: `grep a1b2c3 /var/log/app.json | jq` → 4 log lines, full causal chain, root cause obvious.

The pattern: middleware generates a UUID per request, stamps it into the contextvar, returns it on the response (typically as an `X-Request-ID` response header), and includes it on every log line. If a client passes `X-Request-ID` *in*, prefer their value (so a load balancer or upstream service can supply one and the chain stays unified). If they don't, generate a fresh one.

The one practical fact for today: every request must produce a `request_id`, every log line during that request must carry it, and the response should expose it via `X-Request-ID`.

*Reference: <https://en.wikipedia.org/wiki/Tracing_(software)>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run structured logging and error handling in real FastAPI services — not a second teaching pass on the theory above.

- **Every log line is JSON with named fields — no formatted strings, ever.** `logger.info(f"user {user_id} did X")` is dead-on-arrival in a log aggregator. Pick `structlog` (or stdlib + `python-json-logger`) once at startup and make it the only logger anyone in the codebase uses. Grep-by-field beats grep-by-substring on day one.
- **`request_id` lives in a `ContextVar`, set once in middleware, never threaded through call signatures.** Passing it as an argument pollutes every function; reading it from a contextvar in a structlog processor stamps every line for free. Honour an incoming `X-Request-ID` if a proxy supplied one — that keeps the trace unified across services.
- **One global `Exception` handler that re-raises `HTTPException` (or registers a separate handler for it).** Catch-all that swallows `HTTPException` turns your 404s into 500s and is the single most common logging-related outage. Either check `isinstance(exc, HTTPException)` and re-raise, or register the broad handler last so FastAPI's built-in 404/422 path runs first.
- **Never leak the traceback in the response body — only the `request_id`.** Tracebacks expose file paths, library versions, sometimes credentials embedded in connection strings. The response gets `{"error": "internal", "request_id": rid}`; the full traceback goes to `log.exception(...)` where the on-call engineer can find it via `grep $rid`.
- **Test the log shape, not just the response.** A test that asserts "this code path emits a JSON line with `error_code=X` and `request_id` present" catches the regression where someone replaces `log.info(...)` with `print(...)` during debugging. Capture log output with `caplog` and assert on parsed JSON.

## Exercises

### 1. Reproduce — JSON logging + request_id
- **Task:** Configure structlog (or stdlib + python-json-logger). Middleware sets a contextvar with request_id. All logs include it.
- **Definition of Done:** A request produces multiple log lines, all with the same `request_id`.
- **Acceptance Criteria:**
  - [ ] Log lines are valid JSON.
  - [ ] `request_id` field present on every log line emitted during a request.
  - [ ] Logs from BEFORE/AFTER the request lifecycle do not carry stale request_id.

### 2. Reapply — Custom exception handler
- **Task:** Register a global handler for `Exception` that logs with traceback and returns `{"error": "internal", "request_id": "..."}` with HTTP 500.
- **Definition of Done:** Trigger a deliberate exception, see clean 500 response and detailed log line.
- **Acceptance Criteria:**
  - [ ] No traceback leaked in HTTP response body.
  - [ ] Traceback IS in the log.
  - [ ] `HTTPException` is NOT swallowed by this handler (it should still produce its own status).

## Self-Check

- `grep request_id` in logs for a request; you can trace the entire lifecycle.
