# Day 24 — CORS, Rate Limiting, Body Size, Security Headers

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 23 — Structured Logging, Request IDs, Error Handling](./day-23-logging-errors.md) · Next: [Day 25 — Configuration and Secrets](./day-25-config-secrets.md)

**Phase:** 4 — Production Hardening

**Measurable goal:** App accepts requests from a configurable allowed-origins list (CORS), rate-limits per IP and per user, caps body size, and sets baseline security headers.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### CORS and FastAPI CORSMiddleware

CORS — Cross-Origin Resource Sharing — is the browser's "should this JavaScript on origin A be allowed to talk to API B?" check. The same-origin policy in browsers blocks JS at `https://game.example.com` from calling `https://api.example.com` *unless the API explicitly opts in* via response headers. CORS is **only** a browser thing — `curl`, your Unity client, mobile apps, and your test suite ignore it entirely. It exists to protect users from a malicious site silently issuing requests to a banking API using the user's existing cookies.

The mechanism: before a "non-simple" request (anything beyond a basic GET/POST with a couple of header types), the browser sends an `OPTIONS` *preflight* request asking "is method X from origin A allowed?". The server replies with `Access-Control-Allow-Origin`, `Access-Control-Allow-Methods`, etc. If the headers don't approve the actual request, the browser refuses to send it.

FastAPI ships `CORSMiddleware` to handle this declaratively:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://game.example.com"],   # exact match list, no wildcards in prod
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "X-Time-Token", "Content-Type"],
)
```

Two traps. First: `allow_origins=["*"]` and `allow_credentials=True` is silently ignored by browsers — pick a real list of origins. Second: read the allowed origins from an env var (e.g., `CORS_ALLOW_ORIGINS=https://game.example.com,https://staging.example.com`) so production and staging can differ without code changes.

The one practical fact for today: CORS is enforced by the browser, configured by the server, and you whitelist the *origin* (scheme + host + port), not the path.

*Reference: <https://fastapi.tiangolo.com/tutorial/cors/>*

### Rate Limiting via slowapi

Rate limiting answers "how many requests is this caller allowed in this window?". Without it, a single buggy or malicious client can DOS your endpoint or burn through your Postgres connection pool. The basic counters are `(key, window) -> count`: e.g., per IP, per minute.

`slowapi` is the de-facto Python middleware for this. It wraps Flask-Limiter's algorithms with FastAPI hooks. Define a `Limiter`, hand it a `key_func` that extracts the throttle key from the request (IP by default; you can use authenticated user ID), and decorate routes:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_handler)

@app.post("/scores")
@limiter.limit("10/minute")
async def submit_score(request: Request, ...):
    ...
```

When a caller exceeds their limit, slowapi raises `RateLimitExceeded` and the registered handler returns HTTP **429 Too Many Requests** with a `Retry-After` header (in seconds) telling the client when to try again. Storage for the counters defaults to in-process memory — fine for a single-instance dev setup, but useless if you scale to multiple workers because each has its own counter. For production with >1 worker, point slowapi at Redis (`storage_uri="redis://..."`) so the counters are shared.

The one practical fact for today: per-IP `100/minute` global, per-route `10/minute` on `/scores`, and 429 responses always include `Retry-After`.

*Reference: <https://slowapi.readthedocs.io/en/latest/>*

### Body Size Enforcement

Without a body-size cap, a single attacker streams a 50 GB request body, your server faithfully reads it into memory, and you OOM. The fix is to reject any request whose `Content-Length` exceeds a sane cap (say 1 MB for a JSON game backend) before you read the body.

There are three layers where you can enforce this:

1. **Reverse proxy** (Caddy, nginx) — easiest and cheapest, drops the request before Python even sees it. We will do this on Day 28 when Caddy enters the picture.
2. **ASGI server** (Uvicorn) — Uvicorn does *not* expose a body-size flag (the `--limit-max-requests` setting is the unrelated "restart worker after N requests" knob). So you cannot rely on it.
3. **FastAPI middleware** — what we will do today: read `Content-Length` from the request headers, return 413 Payload Too Large if it exceeds the cap.

```python
@app.middleware("http")
async def cap_body_size(request: Request, call_next):
    cl = request.headers.get("content-length")
    if cl is not None and int(cl) > 1_048_576:        # 1 MB
        return JSONResponse(status_code=413, content={"error": "payload too large"})
    return await call_next(request)
```

This is a check-the-header guard — a determined attacker could send `Transfer-Encoding: chunked` without `Content-Length` and stream a huge body anyway. That is the proxy's job to stop. The middleware catches the lazy 99% case; the proxy catches the rest.

The one practical fact for today: enforce a 1 MB cap by reading `Content-Length` in middleware and returning 413; remember the proxy will be the real defense in production.

*Reference: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/413>*

### Baseline Security Headers

Browsers honour a small set of response headers that turn off footguns. These are cheap to set, they apply to every response, and they neutralise common classes of attacks. The minimum useful set:

- `X-Content-Type-Options: nosniff` — tells the browser "do not guess MIME types from content; trust the `Content-Type` I sent". Stops a `.json` file from being interpreted as JS or HTML.
- `Referrer-Policy: no-referrer` — strips the `Referer` header on outgoing links from your responses, so URLs containing tokens don't leak to third-party sites.
- `Strict-Transport-Security: max-age=31536000; includeSubDomains` — once the browser sees this on HTTPS, it refuses to talk to your domain over plain HTTP for a year. Set this only after you are confident HTTPS is working everywhere (Day 28).
- `Content-Security-Policy` — full CSP is its own multi-day topic and only matters if you serve HTML. For a JSON-only API, you can skip it; if you ever add a docs page, set `default-src 'none'` as a starting point.

A simple middleware adds them to every response:

```python
@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response
```

Verify with `curl -i https://localhost:8000/health` — the headers should appear on every response. Tools like `securityheaders.com` will grade you once the API is deployed.

The one practical fact for today: two headers, set once in middleware, applied to every response — `nosniff` and `no-referrer`.

*Reference: <https://owasp.org/www-project-secure-headers/>*

### Why We Drop the Day 20 Debug Endpoints

On Day 20 you wrote `POST /cache/{key}?value=...&ttl=...` and `GET /cache/{key}` to play with Redis interactively. They were tagged `["debug"]` with the explicit promise to remove them today.

They are removed now because they are an unauthenticated, unrate-limited write surface to your Redis. An attacker who finds them can fill Redis with junk keys (cheap DOS), overwrite real cache entries (cache poisoning), or push values past your size limits. Even with Day 24's rate limiting in front of them, they remain a keys-of-the-castle endpoint nobody outside the dev team has any reason to touch.

The lesson generalises: any "demo" endpoint you add for a feature spike must come with a TODO and a deletion ceremony. The cleanest discipline is "tag it `["debug"]`, file the deletion ticket the same day, remove on the next hardening sweep". You should also confirm the endpoints are gone from `/docs` (Swagger UI) — production OpenAPI should not advertise the API surface area you removed.

The one practical fact for today: hardening = remove the debug endpoints, then re-check `/docs` shows only the real API.

*Reference: <https://owasp.org/www-project-api-security/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run CORS, rate limiting, and edge hardening in real FastAPI services — not a second teaching pass on the theory above.

- **`allow_origins=["*"]` never lands in production. Exact origins, loaded from env, audited per deploy.** Wildcard with credentials is silently broken anyway, and a wide-open CORS policy is how a malicious site impersonates a logged-in user. Treat the origin list as a security control on par with the firewall config.
- **Rate-limit storage MUST be Redis the moment you run more than one worker.** In-memory storage gives each worker its own counter — the practical limit is `4 × declared_limit` with 4 workers, which is "no limit" in incident-response terms. Point slowapi at the same Redis you already run.
- **429 responses always carry `Retry-After`. Always.** Without it, well-behaved clients retry instantly in a tight loop — the rate limiter is now contributing to the storm it was meant to stop. With it, clients can back off intelligently, and your error budget recovers.
- **Body-size cap in middleware *and* at the reverse proxy — the middleware is the lazy 99% case.** Pure `Content-Length` checks lose to chunked encoding; the proxy is what stops a genuinely hostile upload. Day 28's Caddy gets the real cap; today's middleware is the in-app belt-and-braces guard.
- **Debug endpoints have a deletion ticket the day they're added.** Every demo route — `/cache/{key}`, `/echo`, `/debug/*` — is an unauthenticated write surface waiting to happen. Tag them `["debug"]`, file the removal ticket immediately, and audit `/docs` after the hardening sweep to confirm they're gone.

## Exercises

### 1. Reproduce — CORS + rate limiting
- **Task:** Add `CORSMiddleware` reading allowed origins from env `CORS_ALLOW_ORIGINS` (comma-separated). Add `slowapi` with per-IP `100/minute` default and `10/minute` on `/scores` POST.
- **Definition of Done:** Hitting `/scores` 11 times in a minute returns 429 on the 11th.
- **Acceptance Criteria:**
  - [ ] CORS works against an actual browser fetch from a different origin.
  - [ ] Rate limit error is HTTP 429 with `Retry-After` header.
  - [ ] Limits configurable via env.

### 2. Reapply — Body size + headers + cleanup
- **Task:** Middleware that rejects requests with `Content-Length` over 1 MB returning 413. Add a middleware that sets `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`. Remove the `/cache/...` debug endpoints.
- **Definition of Done:** Posting 2 MB returns 413; headers visible in response; debug endpoints 404.
- **Acceptance Criteria:**
  - [ ] All three headers present on every response.
  - [ ] Debug endpoints removed from code AND not in Swagger.
  - [ ] Limit and headers documented in `notes/day-24.md`.

## Self-Check

- Use `curl -i` to inspect headers; use a tiny shell loop to trigger rate limit.
