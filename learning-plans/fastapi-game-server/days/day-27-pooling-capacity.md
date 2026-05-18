# Day 27 — Connection Pooling, DB Tuning, Capacity Math

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 26 — Dockerize the Stack with docker-compose](./day-26-docker-compose.md) · Next: [Day 28 — Deploy to a Cloud VM with Caddy + HTTPS](./day-28-deploy-vm-caddy.md)

**Phase:** 4 — Production Hardening (Phase 4 wraps up here)

**Measurable goal:** Engine pool sized correctly for expected concurrency; PG `max_connections` raised; capacity-back-of-envelope written explaining how the system serves 500–1000 CCU on one VM.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### SQLAlchemy `pool_size`, `max_overflow`, `pool_pre_ping`

Opening a Postgres connection is *expensive*: TCP handshake, TLS, authentication, server-side process fork — easily 30–100 ms each. Doing that on every request would crater throughput. A **connection pool** solves this by keeping a set of already-open connections idle and handing them out per request, returning them after use. Think of it as `ObjectPool<DbConnection>` in Unity terms — pre-allocated and recycled.

SQLAlchemy's async engine has three knobs that matter:

```python
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine(
    settings.database_url,
    pool_size=20,         # connections kept open at idle
    max_overflow=10,      # extra connections allowed under burst
    pool_pre_ping=True,   # test "SELECT 1" before lending out
)
```

- **`pool_size`** is the steady-state count. The pool holds this many connections open even when idle, so the next request gets one for free.
- **`max_overflow`** is how many *extra* connections the pool will create under burst. With the values above, the engine can use up to 30 simultaneous connections before requests start queueing. Overflow connections are closed when returned, not kept idle.
- **`pool_pre_ping=True`** issues a tiny `SELECT 1` before handing out a connection. It catches the case where the DB silently dropped the connection (network blip, PG restart, idle timeout from a load balancer). Cost: one extra round-trip per checkout. Worth it; the alternative is mystery `OperationalError`s in production.

The one practical fact for today: `pool_size` + `max_overflow` is your hard ceiling on simultaneous in-flight DB operations from this process. Pick numbers that fit under PG's `max_connections` budget across all your processes.

*Reference: <https://docs.sqlalchemy.org/en/20/core/pooling.html>*

### Postgres `max_connections` and the Cost per Connection

`max_connections` is a Postgres server-level setting that caps how many client connections it will accept. The default on stock Postgres 16 is **100**. Each connection in Postgres is backed by a *separate OS process* (not a thread, unlike MySQL or SQL Server) and reserves roughly 5–10 MB of RAM for its private buffers, plan cache, and stack. So 200 connections costs ~1–2 GB of RAM *before* you've cached a single page.

```sql
SHOW max_connections;          -- check current ceiling
ALTER SYSTEM SET max_connections = 200;  -- raise it (requires restart)
SELECT count(*) FROM pg_stat_activity;   -- how many are in use right now
```

You override it in compose by passing a flag to the postgres image: `command: postgres -c max_connections=200`. Two implications matter for capacity planning. First, your *total* pool capacity across all app processes — N workers × (pool_size + max_overflow) — must be **less than** `max_connections`, leaving headroom for `psql`, migrations, monitoring, and other clients. Second, raising `max_connections` is not free: at high counts (1000+) you pay so much in process overhead that throughput *drops*. The classic answer beyond a few hundred is **PgBouncer**, an external connection pooler that multiplexes thousands of client connections onto a small fixed set of real PG connections — out of scope for today, but the name to remember when one VM stops being enough.

The one practical fact for today: 200 is a healthy ceiling on a 4 GB VM; sum your app pools and stay well under it.

*Reference: <https://www.postgresql.org/docs/current/runtime-config-connection.html>*

### Asyncio + Uvicorn Workers Process Model

Python has the GIL — the global interpreter lock — which means one Python *process* executes at most one bytecode instruction at a time. CPU-bound parallelism therefore needs multiple processes, not threads. Async I/O (which we wrote on Day 5) sidesteps the GIL for I/O-bound code by running thousands of coroutines on a single event loop in a single process.

Uvicorn's process model reflects this: one **master** process plus N **worker** processes, each running its own event loop. You scale across CPU cores by adding workers (`--workers 4`) and across concurrency *within* a core by writing async code so a worker can juggle many in-flight requests while waiting on I/O.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Two consequences for a game backend. First, **no shared state in process memory** between workers: a Python dict cache in `app.state` is per-worker, so 4 workers means 4 copies. Use Redis for shared state. Second, **each worker has its own DB pool**. If `pool_size=20, max_overflow=10` and `--workers 4`, the *cluster* can hold (20+10) × 4 = 120 connections at peak — that has to fit under PG's `max_connections`.

Workers count rule of thumb: for I/O-bound workloads (most game backends), `workers = 2 × CPU cores` is a reasonable starting point. CPU-bound workloads (image processing, ML inference) want `workers = CPU cores` and you scale via the cluster, not the worker count.

The one practical fact for today: total DB connections at peak = workers × (pool_size + max_overflow). Plan your numbers backwards from PG's `max_connections`.

*Reference: <https://www.uvicorn.org/deployment/#running-with-multiple-workers>*

### Back-of-Envelope Capacity Math

Capacity planning sounds intimidating but reduces to one inequality: **average concurrent in-flight requests ≤ your pool size**. Little's Law in plain English: if `λ` is request rate and `W` is average response time, then `L = λ × W` is the average number of requests in flight at any instant.

Worked example for 1000 CCU on a typical game pattern:

- Each user issues 1 request every 5 s on average → per-user rate = 0.2 req/s.
- Total request rate λ = 1000 × 0.2 = **200 req/s**.
- Average response time W (mostly DB-bound, p95 100 ms, average ~50 ms) = **0.05 s**.
- Average in-flight L = 200 × 0.05 = **10 concurrent requests**.

Ten concurrent in-flight requests is well under our 20+10 pool. Even at p95 latency (100 ms) we have 200 × 0.1 = 20 concurrent — still inside the steady pool. The pool only saturates if either rate spikes (level-completion burst, push-notification stampede) or latency degrades (a slow query, GC pause). Both are *the* failure modes you watch for in monitoring.

Now stress-test the math. If users heartbeat every 1 s instead of every 5 s, λ = 1000 req/s, L at 50 ms = 50 concurrent — exceeds the pool, requests queue, latency climbs, more requests pile up: classic congestion collapse. The fix is either fewer requests (less chatty client), faster responses (caching, indexes), or more capacity (bigger pool, more workers, second VM).

The one practical fact for today: write the math down with your assumed numbers; compare to your configured pool; identify the first bottleneck (DB pool, CPU, Redis ops) before traffic finds it for you.

*Reference: <https://en.wikipedia.org/wiki/Little%27s_law>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually size pools and plan capacity for real FastAPI game backends — not a second teaching pass on the theory above.

- **Capacity arithmetic before every config bump: `workers × (pool_size + max_overflow) ≤ PG max_connections × 0.8`.** The 80% leaves headroom for `psql`, migrations, monitoring, and the one ad-hoc query that breaks the lock during an incident. Write the inequality down in `notes/capacity.md`; refer to it whenever someone raises a number.
- **`pool_pre_ping=True` is on. The latency cost is real but it's cheaper than the 3 a.m. `OperationalError` party.** Idle connections die silently — proxy timeouts, PG restarts, network blips — and the next checkout fails. A `SELECT 1` per checkout is one extra round-trip; that's nothing next to a midnight wake-up call.
- **No shared state in `app.state` once you go past one worker — Redis is the only correct cache for cross-worker state.** Workers are separate Python processes with separate dicts; an in-memory cache that "works in dev" silently goes 4-way inconsistent in prod with 4 workers. If a value must be the same across the cluster, it lives in Redis.
- **Beyond ~200 PG connections, the answer is PgBouncer (transaction pooling), not raising `max_connections` further.** Postgres process-per-connection cost is non-linear; throughput *drops* past a few hundred connections on most hardware. The honest path is a bouncer in front; the dishonest one is "let me bump it to 500 real quick".
- **Capacity write-up is a living document: numbers, assumptions, and which metric tells you the assumption broke.** "p95 < 100 ms assuming λ = 200 req/s; if p95 climbs, the assumption to re-check first is W (slow query) or pool saturation (active connections at max)." That's actionable. "Should be fine" is not.

## Exercises

### 1. Reproduce — Tune pools
- **Task:** Set engine `pool_size=20, max_overflow=10, pool_pre_ping=True`. In docker-compose, set PG `command: postgres -c max_connections=200`. Verify in `psql` with `SHOW max_connections;`.
- **Definition of Done:** Settings applied; `SHOW max_connections;` returns 200.
- **Acceptance Criteria:**
  - [ ] Pool sizes are settings (env-tunable).
  - [ ] PG max_connections override visible.
  - [ ] App still starts and serves traffic.

### 2. Reapply — Capacity write-up
- **Task:** In `notes/day-27-capacity.md`, write a 1-page back-of-envelope: assume each user issues 1 request every 5 seconds on average, p95 endpoint latency 100 ms, derive concurrent in-flight requests for 1000 CCU, compare to your pool, propose monitoring metrics.
- **Definition of Done:** Document exists and the math checks out.
- **Acceptance Criteria:**
  - [ ] Numbers are explicit, not "should be fine".
  - [ ] Identifies bottleneck candidate (CPU? DB pool? Redis ops?).
  - [ ] Lists at least 3 metrics to watch in production.

## Self-Check

- Argue with your math. If a user pattern changes (e.g., chatty heartbeats every 1s), what breaks first?
