# Day 29 — Load Test with Locust + Basic Monitoring

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 28 — Deploy to a Cloud VM with Caddy + HTTPS](./day-28-deploy-vm-caddy.md) · Next: [Day 30 — Final Assessment and Demo](./day-30-final-assessment.md)

**Phase:** 5 — Deploy and Validate

**Measurable goal:** Run a Locust load test that simulates the realistic traffic pattern for 1000 CCU and confirm the deployed VM holds up (p95 < 200 ms on `/scores` GET, no 5xx errors).

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Locust Basics

**Locust** is a Python load-testing tool where you describe a virtual user as a Python class. Each instance of that class runs in a coroutine on the load-gen machine, hitting your endpoints on a schedule. It is the closest "load testing in code I can read" tool you'll find — JMeter is XML-driven, k6 uses JavaScript; Locust uses plain Python with HTTP via a `requests`-style client.

```python
# locustfile.py
from locust import HttpUser, task, between

class GamePlayer(HttpUser):
    wait_time = between(4, 6)  # 1 request per ~5 seconds per user
    token = "Bearer test-token-for-user-42"

    def on_start(self):
        self.client.headers["Authorization"] = self.token

    @task(80)
    def read_leaderboard(self):
        self.client.get("/scores?limit=50")

    @task(15)
    def save_state(self):
        self.client.put("/saves", json={"version": 1, "data": {"hp": 100}})

    @task(5)
    def submit_score(self):
        self.client.post("/scores", json={"value": 1234})
```

`@task(N)` is a *weight*, not a percentage — Locust normalises across tasks (here 80+15+5 = 100, conveniently a percentage). `wait_time` is per-user idle between tasks. You launch with `locust -f locustfile.py --host https://api.yourdomain.dev` and open `http://localhost:8089` for a web UI to dial in concurrent user count and ramp rate.

The one practical fact for today: a Locust user is a Python class with `@task` methods; concurrency comes from running thousands of them on one or more load-gen machines.

*Reference: <https://docs.locust.io/en/stable/>*

### Smoke vs Load vs Stress

These three words are often used loosely. Pin them down:

- **Smoke test**: small, brief, "does it respond at all?". 1–10 virtual users for 30 seconds. Run before every load test to catch dumb config errors (wrong URL, expired token, broken endpoint) without waiting an hour to find out. Pass criterion: zero errors.
- **Load test**: realistic traffic at your *target* concurrency, sustained long enough for things to settle (5–15 minutes minimum). Ramp users up over a minute, hold steady, then ramp down. Pass criterion: latency under SLO, error rate near zero, resource usage within headroom. **This is what your Day 29 measurement is.**
- **Stress test**: deliberately push *beyond* the target until something breaks, to find where and how it breaks. Triple the user count, halve the response timeout. Pass criterion: failure mode is graceful (rejected requests with 503, not crashed processes; latency degrades smoothly, not a cliff).

You also hear about **soak tests** (run for hours/days to find leaks) and **spike tests** (sudden jump from idle to peak). All variations on the same theme: pick a traffic shape, measure, learn.

The one practical fact for today: smoke before load, every time. Five seconds of smoke saves five minutes of confused load-test debugging.

*Reference: <https://docs.locust.io/en/stable/writing-a-locustfile.html>*

### Basic Monitoring on a Budget

You don't need Datadog to debug a game backend at this scale. Four free tools cover 90% of the value:

- **`htop`** — interactive `top`, shows per-CPU usage, memory pressure, process list. Run on the VM during a load test; if any CPU pegs at 100%, that's your bottleneck. Look at `load average` — values much higher than CPU count mean things are queueing.
- **`docker stats`** — one-line summary per container of CPU%, memory, network I/O, block I/O. Tells you *which* container is hot. If `db` is at 95% CPU and `api` is at 30%, the bottleneck is queries, not Python.
- **Postgres `pg_stat_activity`** — system view that lists every active connection and what it is doing. The single most useful query during a load test:

  ```sql
  SELECT state, count(*) FROM pg_stat_activity GROUP BY state;
  -- active = currently executing
  -- idle in transaction = held by app, doing nothing — bug smell
  -- idle = pooled, available
  ```

  If `active` is your pool max and growing, the pool is saturated — requests are queueing in the app waiting for a connection.

- **Redis `INFO`** — `redis-cli INFO stats` shows ops/sec, hit/miss ratio, connected clients, memory usage. For our leaderboard, watch `instantaneous_ops_per_sec` and `used_memory_human`.

Together they give you a live snapshot from four angles: machine, container, DB, cache. When a fancier stack matters later, the names to look up are Prometheus + Grafana + node_exporter + postgres_exporter; until then this kit is enough.

The one practical fact for today: open four terminals (htop, docker stats, psql, redis-cli) on the VM during the load test. The bottleneck is whichever one turns red first.

*Reference: <https://www.postgresql.org/docs/current/monitoring-stats.html>*

### p95 vs Average Latency

"Average response time was 80 ms" is the most-quoted, least-useful latency number in production engineering. The reason: averages hide tails. A system where 99% of requests take 50 ms and 1% take 5 seconds has an average of ~100 ms — looks healthy, feels terrible. That 1% is exactly the user who ragequits.

**Percentiles** preserve the tail. p50 ("median") is the request right in the middle when sorted by latency: half are faster, half are slower. p95 means "95% of requests were at least this fast"; equivalently, the slowest 5% were slower than p95. p99 is the same idea, deeper into the tail.

```
1000 requests sorted by latency:
- p50 = 50ms      (median, the typical request)
- p95 = 180ms     (only 50 requests were slower than this)
- p99 = 600ms     (only 10 requests were slower than this)
- max = 4200ms    (one hellish request)
```

For an interactive game backend, **p95 is the SLO that matters** — it's "the bad-but-not-rare experience". p99 catches stuttering that 1% of users notice and tweet about. The average is a distractor; do not optimise it.

How to measure: Locust's web UI shows median (p50), p95, p99, p99.9, max per endpoint, updated in real time. That column is where you stare during a load test, not the "average response time" column.

The one practical fact for today: p95 < 200 ms on read endpoints is the bar; if it's not, average being fine doesn't save you.

*Reference: <https://docs.locust.io/en/stable/configuration.html#statistics>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run load tests and bottleneck-hunt in real game backends — not a second teaching pass on the theory above.

- **Smoke test for 30 s before every full load run — no exceptions.** A typo in the URL, an expired token, a `Content-Type` mismatch produces 100% errors in the first 10 s anyway; you may as well find that in 30 s of 1-user smoke, not 5 min of 1000-user load. The smoke also catches the load-gen machine running out of file descriptors before you blame the app.
- **p95 is the SLO. The average is a distractor; do not optimise it.** A user does not feel "the average". They feel the slow request that arrived between two fast ones. Stare at the p95 / p99 columns in the Locust UI; if the average looks great but p99 is 4 s, that 1% is your retention problem.
- **Four terminals open during a load test: `htop`, `docker stats`, `psql` for `pg_stat_activity`, `redis-cli INFO stats`.** One angle is never enough — `htop` says "CPU's fine", `docker stats` says "api container hot", `pg_stat_activity` says "pool maxed, requests queueing". The bottleneck is whichever one turns red first; finding it without all four is guesswork.
- **`idle in transaction` in `pg_stat_activity` is *always* a bug.** It means a connection is checked out, in a transaction, and doing nothing — almost always an `await session.commit()` that was forgotten, or a long-running Python computation inside a transaction. Even one or two of these will starve the pool under load.
- **Load test findings live as `notes/day-29.md` with concrete numbers and a named bottleneck — not "looks good".** "p95 was 173 ms at 1000 CCU; DB pool peaked at 22/30; bottleneck candidate: `/scores` GET hits the leaderboard query without caching" is a finding. "Performance was fine" is a vibes report. Write the former; commit it.

## Exercises

### 1. Reproduce — Locust scenario
- **Task:** Write `locustfile.py` with a `User` class that: signs in once with a test Firebase token (or a dev-mode bearer), then loops: 80% GET `/scores?limit=50`, 15% PUT `/saves`, 5% POST `/scores`. Pace at 1 request per 5 seconds per simulated user.
- **Definition of Done:** Locust web UI runs, ramps to 1000 users without crashing the load gen client.
- **Acceptance Criteria:**
  - [ ] Realistic mix matches the percentages above.
  - [ ] Test user data is isolated (cleanup script or dedicated test user range).
  - [ ] Locust report saved to `notes/day-29-loadtest.html`.

### 2. Reapply — Run the test, observe, write findings
- **Task:** Run for 5 minutes at 1000 CCU. While it runs, watch `docker stats`, `pg_stat_activity` (count active connections), `redis-cli INFO stats`. Capture screenshots / numbers. Then write `notes/day-29.md` with: numbers achieved, bottleneck observed (if any), one concrete change you would make next.
- **Definition of Done:** Document with real measured numbers (not guesses) and a named bottleneck or "no bottleneck found, here's why."
- **Acceptance Criteria:**
  - [ ] p95 < 200 ms on `/scores` GET, OR a documented reason why not + plan to fix.
  - [ ] 0% 5xx errors during steady state.
  - [ ] DB connection count under your configured pool max during the test.
  - [ ] Notes mention CPU%, RAM%, and disk I/O at peak.

## Self-Check

- Could you reproduce these numbers a week from now from the notes alone? If not, add what's missing.
