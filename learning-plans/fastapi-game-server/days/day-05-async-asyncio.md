# Day 05 — Async/Await, Coroutines, asyncio

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 04 — Iterables, Comprehensions, Exceptions, File I/O](./day-04-iterables-exceptions-io.md) · Next: [Day 06 — HTTP/REST Refresher and First FastAPI App](./day-06-fastapi-first-app.md)

**Phase:** 1 — Python Foundations (Phase 1 wraps up here)

**Measurable goal:** Write an async function that fetches 5 URLs concurrently, measures total wall-clock time, and proves it is shorter than sequential. Explain in 2 sentences the difference between concurrency and parallelism in Python's asyncio model.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### `async def`, `await`, Coroutines, and the Event Loop

A function declared with `async def` is not a function in the usual sense — calling it does **not** run the body. It returns a *coroutine object*, a paused-at-the-start description of work to be done. Something else has to actually drive it: the *event loop*. This is the same mental model as C#'s `async`/`await` over a `Task`, except in Python `await` is what hands control back to the loop and lets other coroutines run.

```python
import asyncio

async def fetch(url: str) -> int:
    print(f"start {url}")
    await asyncio.sleep(1)        # 'park' here for 1s, let the loop run others
    print(f"done {url}")
    return 200

async def main() -> None:
    a = await fetch("a")          # one at a time, sequential
    b = await fetch("b")

asyncio.run(main())
```

`asyncio.run(...)` is the bridge from synchronous code into the loop: it creates a fresh event loop, schedules the top-level coroutine, runs until done, then closes the loop. You should call it once, at the very top of your program. Inside library code that's already async, you don't call `asyncio.run` — you just `await` things.

`await` only works inside an `async def` function. The rule "if you `await` something, the function holding the `await` must itself be `async`" cascades all the way up — the colour rule from the famous "what colour is your function" essay. FastAPI takes care of the entry point for you: when you write `async def` route handlers, FastAPI awaits them inside its own loop.

The one practical fact for today: `async def` returns a coroutine; `await` runs it and yields control to the loop while it waits; `asyncio.run(main())` is the one-call entry point at the top of a script.

*Reference: <https://docs.python.org/3/library/asyncio-task.html>*

### `asyncio.gather` and `asyncio.create_task`

`await coro` in a sequence runs them one after another. To run them *concurrently* — overlapping the waiting — you schedule them all and then wait for all to finish. Two common APIs do this:

```python
import asyncio

async def fetch(url): ...

# Option 1: gather — run N coroutines concurrently, get all results back as a list.
results = await asyncio.gather(fetch("a"), fetch("b"), fetch("c"))

# Option 2: create_task + await — schedule first, await later. Useful when you need the
# Task handle (to cancel it, or to await it later in the function).
t1 = asyncio.create_task(fetch("a"))
t2 = asyncio.create_task(fetch("b"))
result_a = await t1
result_b = await t2
```

`asyncio.gather` is the workhorse: pass coroutines, get back a list of results in the same order. By default, if any coroutine raises, `gather` cancels the rest and re-raises; pass `return_exceptions=True` to get exceptions back in the result list instead.

`create_task` schedules a coroutine to run on the loop *immediately* (the moment you next yield control via an `await`) and returns a `Task` object — a handle you can cancel, check status on, or await. Use it when you need to fire-and-track work, not just wait on a fixed batch. This is similar to `Task.WhenAll` (gather) versus `Task.Run` returning a `Task` (create_task) in C#.

The one practical fact for today: serial `await` is sequential; `asyncio.gather(*coros)` is the one-liner that runs them concurrently and returns results in order.

*Reference: <https://docs.python.org/3/library/asyncio-task.html#asyncio.gather>*

### `httpx` Async Client

`httpx` is a third-party HTTP client that supports both sync and async out of the box. The async form is the one FastAPI tests and async backend code use. The shape mirrors `requests` but with `await`:

```python
import httpx

async def fetch_status(url: str) -> int:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return response.status_code
```

Two things to notice. First, `async with httpx.AsyncClient() as client:` — the client itself is an *async context manager*. Like the `with` statement on Day 04, but the enter/exit run inside the loop. Reusing one client across many requests is faster (it pools TCP connections); creating a fresh one per request is wasteful. So for batched work, create the client **once**, pass it down, and `await` many `client.get(...)` calls inside.

Second, the actual HTTP request is just `await client.get(url)`. The `Response` object exposes `.status_code`, `.text`, `.json()`, `.headers`, etc. — same surface as the popular `requests` library.

When combined with `asyncio.gather`, you get genuine concurrent IO:

```python
async def fetch_all(urls: list[str]) -> list[int]:
    async with httpx.AsyncClient() as client:
        return list(await asyncio.gather(*(fetch_one(client, u) for u in urls)))

async def fetch_one(client: httpx.AsyncClient, url: str) -> int:
    r = await client.get(url)
    return r.status_code
```

The one practical fact for today: open one `AsyncClient` inside an `async with`, and gather many `await client.get(...)` calls to overlap the waits.

*Reference: <https://www.python-httpx.org/async/>*

### The GIL — Concurrency vs Parallelism

CPython has a Global Interpreter Lock (GIL): only one thread can execute Python bytecode at a time inside a single process. That means `threading.Thread` does **not** give you parallel CPU. It gives you concurrency for IO-bound code (because threads release the GIL while blocked on syscalls), but for compute, two threads run no faster than one. This is the famous Python gotcha that surprises developers from C#/Java where threads are real parallel cores.

`asyncio` is also concurrency, **not** parallelism. It runs one coroutine at a time on a single OS thread, switching between them whenever one hits an `await` that has to wait. The win is that thousands of coroutines can be "in flight" at once with almost no overhead, because they're not real OS threads. As long as the work is dominated by waiting — network calls, disk reads, database round-trips — asyncio gives near-linear speedup over sequential code.

The catch: a coroutine that does heavy CPU work (a tight numerical loop, a SHA-256 over a big buffer, JSON-encoding a huge object) **blocks the entire event loop** for the duration. While it runs, no other coroutine can make progress, every other in-flight HTTP request hangs. The fix is to push CPU-bound work off the loop entirely:
- `await asyncio.to_thread(slow_cpu_function, args)` runs it in a thread pool — OK if not too frequent.
- For real parallelism, use `multiprocessing` or `concurrent.futures.ProcessPoolExecutor` to spawn separate processes (each with its own GIL).

For our backend, the rule is simpler: keep CPU work in handlers under a few milliseconds. If it's heavier than that, do it offline.

The one practical fact for today: `asyncio` is *one thread cooperatively yielding on `await`*. Anything that doesn't `await` for longer than ~10ms is a latency bug.

*Reference: <https://docs.python.org/3/library/asyncio.html>*

### Why FastAPI is Async

A traditional sync web server (Flask on gunicorn workers, Django classic) handles one request per worker thread. While a request is waiting on the database, that whole thread sits idle. To serve N concurrent slow requests you need at least N threads or processes — and threads cost real memory.

FastAPI is built on ASGI and runs on an async event loop. A single worker can have thousands of in-flight requests at the same time, all parked on `await db.fetch(...)` or `await client.get(...)`, with the loop multiplexing between whichever one becomes ready next. For a backend that mostly does "validate input → query DB → call upstream service → return JSON" — IO all the way — this is dramatically more efficient per CPU core.

That is why `async def` route handlers are the default in FastAPI, and why every IO library you'll pair with it (`httpx`, SQLAlchemy 2.0 async, `asyncpg`, `redis.asyncio`) has an async API. The chain has to stay async end-to-end: a sync `time.sleep(1)` or a sync DB driver inside an async handler blocks the loop and ruins throughput, exactly per the GIL rule above.

The one practical fact for today: every IO call inside a FastAPI handler should be `await`able; if it isn't, the handler stalls every other in-flight request on that worker.

*Reference: <https://fastapi.tiangolo.com/async/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run async I/O in real FastAPI backend services — not a second teaching pass on the theory above.

- **Never call a sync-blocking function (`time.sleep`, `requests.get`, sync DB driver) inside an `async def` handler.** It blocks the *entire* event loop for every other in-flight request on that worker — one offender drags p99 latency into the seconds. Use `await asyncio.sleep`, `httpx.AsyncClient`, and the async variant of every driver.
- **One `AsyncClient` per logical scope, not per call.** Creating `httpx.AsyncClient()` per request throws away the TCP connection pool and adds ~5–20 ms per call. In FastAPI, build one in lifespan and inject it via `Depends`; in scripts, wrap the whole batch in one `async with`.
- **`asyncio.gather` for fixed batches, `create_task` for fire-and-track, neither for unbounded concurrency.** Gathering 10k coroutines at once will open 10k sockets and DOS your own database. Wrap fan-out in `asyncio.Semaphore` (or `asyncio.gather` over chunks) when N comes from user input.
- **CPU work over ~10 ms goes off the loop, full stop.** `await asyncio.to_thread(fn, *args)` for occasional CPU; `ProcessPoolExecutor` for sustained CPU. A tight loop inside a handler doesn't just slow that handler — it stalls every concurrent request on the worker.
- **`return_exceptions=True` on `gather` when partial success is acceptable; default behaviour otherwise.** The default cancels siblings and re-raises the first error — usually what you want for "all-or-nothing" workflows. Flipping the flag is an explicit signal that the caller will inspect each result.

## Exercises

### 1. Reproduce — Concurrent fetch
- **Task:** Write `fetch_all(urls: list[str]) -> list[int]` returning HTTP status codes, using `httpx.AsyncClient` and `asyncio.gather`.
- **Definition of Done:** Function returns 5 status codes for 5 URLs.
- **Acceptance Criteria:**
  - [ ] Uses `async with httpx.AsyncClient()` to manage the client.
  - [ ] Uses `asyncio.gather`.
  - [ ] No use of `asyncio.run()` inside the function (caller decides).

### 2. Reapply — Sequential vs concurrent timing
- **Task:** Write a script that calls `fetch_all` once concurrently and once via a loop with `await` per request, prints both wall-clock times.
- **Definition of Done:** Concurrent time is at least 2× faster against URLs with non-trivial latency (use `https://httpbin.org/delay/1`).
- **Acceptance Criteria:**
  - [ ] Output prints both timings labeled clearly.
  - [ ] Concurrent < sequential by at least a factor of 2.
  - [ ] Learner explains in one sentence why CPU-bound `time.sleep(1)` would NOT show this speedup (must use `asyncio.sleep`).

## Self-Check

- Replace one URL with a CPU-bound `for` loop counting to 10 million inside the coroutine. Observe how it blocks the event loop. Restore.
