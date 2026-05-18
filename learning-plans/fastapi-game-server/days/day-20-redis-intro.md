# Day 20 — Redis Intro

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 19 — Server Time Endpoint and Replay Protection](./day-19-server-time-replay.md) · Next: [Day 21 — Leaderboard with Redis Sorted Sets](./day-21-redis-leaderboard.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** Run Redis 7 in Docker, connect from FastAPI with `redis.asyncio`, set/get a key, and demonstrate one TTL.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Why Redis (In-Memory Speed, Sorted Sets)

Redis is an in-memory key/value store that talks a tiny line-based protocol over TCP. "In-memory" is the load-bearing word: every read and write hits RAM, so single-server throughput is in the 50–100k ops/sec range with sub-millisecond latency. Postgres can only dream of those numbers because it has to durably write to disk. Redis trades durability (configurable, but weaker than a real DB) for raw speed.

For a game backend you reach for Redis whenever a feature is "hot, small, and reshaped often": leaderboards, session caches, rate-limit counters, pub/sub fan-out, ephemeral matchmaking queues. None of those *need* the ACID guarantees of Postgres — they need speed and a few specialised data structures. The killer feature for us is the **sorted set**, which gives you a leaderboard with `O(log N)` insert, `O(log N)` rank lookup, and `O(log N + K)` range queries. Doing the same in Postgres requires a full sort or careful indexing and is an order of magnitude slower at our scale.

A reasonable mental model coming from Unity: think of Redis as a giant shared `Dictionary<string, object>` that lives in another process, but where the values can be richer than just strings — they can be lists, sets, sorted sets, hashes — and every access goes through a network call. You will design with that round-trip in mind: batch where you can (pipelines), avoid loops over individual GETs, and never hold a Redis key open the way you'd hold a DB transaction.

The one practical fact for today: Redis is the right tool when "I want this read in <1 ms and it does not need to survive a full disk crash unaltered".

*Reference: <https://redis.io/docs/about/>*

### Data Types Overview

Redis is *not* schemaless — each key has a specific type, and you use a different command family per type. The five you will meet most:

- **Strings** (`SET`, `GET`, `INCR`): the simplest, also used for binary blobs up to 512 MB. `INCR` is atomic, which makes a string a perfect counter.
- **Hashes** (`HSET`, `HGET`, `HGETALL`): one key holds many field→value pairs, like a `Dictionary<string,string>` per key. Use it for "the user profile cache" so updating one field doesn't mean rewriting the whole object.
- **Lists** (`LPUSH`, `RPOP`, `LRANGE`): doubly-linked list of strings. Cheap push/pop on either end. Use for queues, recent-events buffers.
- **Sets** (`SADD`, `SISMEMBER`, `SINTER`): unordered, unique members. `O(1)` membership test. Use for "users currently online" or tag membership.
- **Sorted Sets** (`ZADD`, `ZRANGE`, `ZSCORE`, `ZREVRANK`): every member carries a `float` *score*, and members are kept sorted by score. This is the leaderboard primitive — Day 21 leans on it entirely.

There are also streams, bitmaps, geo, hyperloglog, but you will not need those today. Each command begins with a letter that hints at the type: `S*` for sets, `H*` for hashes, `L*` for lists, `Z*` for sorted sets. (The `Z` is historical — sorted sets used to be called "z-sets".)

```
SET user:42:name "Hung"          # string
HSET user:42 name "Hung" hp 100  # hash, two fields
ZADD board:default 1500 user:42  # sorted set: score 1500 for member user:42
```

The one practical fact for today: pick the type by access pattern, not by what's familiar. A leaderboard goes in a sorted set, full stop.

*Reference: <https://redis.io/docs/data-types/>*

### TTL and Expiration

Every key in Redis can have a Time-To-Live. After the TTL elapses Redis silently removes the key, and the next `GET` returns `nil` (Python `None`). This is the one feature that makes Redis usable as a cache: you do not need a cleanup job, the keys evaporate on their own.

```
SET sess:abc "user42" EX 3600   # set with 1-hour TTL in one shot
EXPIRE sess:abc 60              # change TTL to 60 seconds
TTL sess:abc                    # remaining seconds; -1 = no TTL, -2 = key gone
PERSIST sess:abc                # remove TTL, key now lives forever
```

The `EX seconds` (or `PX milliseconds`) option on `SET` is by far the most common form — atomically setting both the value and the expiry. Avoid the two-call pattern of `SET` then `EXPIRE`: if your process crashes between them, the key lives forever and you have a slow leak.

For today, you will use TTL on the demo `/cache/{key}` endpoint to prove expiration works (set with `ttl=10`, wait 11 seconds, observe the key is gone). In real features, TTLs anchor *every* cache entry — never store a cache value without one, or your Redis will fill up over weeks and you will be debugging a 4 AM OOM.

The one practical fact for today: use `SET key value EX <seconds>` for the atomic set-with-expiry; check with `TTL`.

*Reference: <https://redis.io/commands/expire/>*

### redis-py Async Client and Pooling

`redis` is the canonical Python client (the package name is `redis`, the historical alias `redis-py` is the same library). Recent versions ship an async client at `redis.asyncio` that is a drop-in for FastAPI. Coming from Unity, the API will feel familiar — methods named after the commands, returning awaitables:

```python
import redis.asyncio as redis

client = redis.from_url("redis://localhost:6379/0", decode_responses=True)

async def demo():
    await client.set("greeting", "hello", ex=10)
    value = await client.get("greeting")     # "hello"
    await client.zadd("board", {"user:42": 1500})
    top = await client.zrevrange("board", 0, 9, withscores=True)
```

`decode_responses=True` makes returned strings real `str` instead of `bytes` — convenient for app code, slightly slower for binary blobs. Use it for now.

**Pooling** matters because every Redis command is a network round-trip. Opening a fresh TCP connection per command would dominate latency. `redis.from_url(...)` returns a client backed by a connection pool: a small set of long-lived TCP connections that requests check out, use, and return. The default pool size (50 in recent versions) is fine for our workload. The lifecycle pattern in FastAPI mirrors what you did for SQLAlchemy: create the client in the lifespan startup hook, store it on `app.state`, and call `await client.aclose()` in shutdown so connections drain cleanly.

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = redis.from_url(REDIS_URL, decode_responses=True)
    if not await app.state.redis.ping():
        raise RuntimeError("redis ping failed")
    yield
    await app.state.redis.aclose()
```

The one practical fact for today: one client per app, created in lifespan, closed on shutdown — never `from_url` per request.

*Reference: <https://redis.readthedocs.io/en/latest/examples/asyncio_examples.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run Redis in real FastAPI game backends — not a second teaching pass on the theory above.

- **One client per app, created in `lifespan`, never `redis.from_url(...)` per request.** The pooled client reuses TCP connections; per-request construction throws that away and serialises traffic on connection setup. Same pattern as the SQLAlchemy engine.
- **Every cache entry gets a TTL on write — `SET key value EX <seconds>`, not `SET` then `EXPIRE`.** The two-call form leaks keys forever when the worker crashes between calls. TTL-less keys are how Redis OOM'd at 3 a.m. becomes a recurring incident.
- **Pick the data type by access pattern — leaderboards in sorted sets, sessions in hashes, counters in strings.** Trying to "leaderboard with a list" is the kind of mistake that survives two refactors. The right structure has the right complexity built in (`ZADD` is O(log N), `ZINCRBY` is atomic, `ZRANGE` is paged).
- **Treat Redis as a fast, lossy cache by default — never the primary store for anything you can't reconstruct.** Default Redis persistence is best-effort; an OS crash can lose the last few seconds. Postgres is the source of truth; Redis is the speed layer.
- **Use `decode_responses=True` for app code, leave it off for binary or perf-critical paths.** The convenience of getting `str` instead of `bytes` is worth it 99% of the time. The 1% where you're shipping protobuf-in-Redis, you'll know.

## Exercises

### 1. Reproduce — Run Redis + connect
- **Task:** `docker run --name gameredis -p 6379:6379 -v gameredis-data:/data -d redis:7`. `pip install redis`. In `app/cache/redis.py`, create an async client connected via env `REDIS_URL`.
- **Definition of Done:** App startup logs "redis ping ok"; ping fails loudly if Redis is down.
- **Acceptance Criteria:**
  - [ ] Client created in lifespan startup, closed in shutdown.
  - [ ] `REDIS_URL` env var, default `redis://localhost:6379/0`.
  - [ ] App refuses to start if Redis is unreachable (fail-fast).

### 2. Reapply — Demo endpoint
- **Task:** Add `POST /cache/{key}?value=...&ttl=10` that SETs and `GET /cache/{key}` that GETs. Demonstrate TTL by waiting 11 seconds.
- **Definition of Done:** Set value visible immediately, gone after TTL expires.
- **Acceptance Criteria:**
  - [ ] After TTL expires, GET returns 404.
  - [ ] No demo data leaks into production paths (these endpoints are for learning only, mark with a `tags=["debug"]` and we will remove them on Day 24).

## Self-Check

- `docker exec -it gameredis redis-cli MONITOR` then hit your endpoints; you should see commands flow.
