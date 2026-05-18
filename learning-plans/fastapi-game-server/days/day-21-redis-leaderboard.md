# Day 21 — Leaderboard with Redis Sorted Sets

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 20 — Redis Intro](./day-20-redis-intro.md) · Next: [Day 22 — Review and Apply: End-to-End Integration Test](./day-22-review-e2e-test.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** `POST /leaderboard/{board_id}/submit` records a user's best score; `GET /leaderboard/{board_id}/top?n=10` returns top N; `GET /leaderboard/{board_id}/around-me?window=5` returns the requesting user's neighborhood.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Sorted Sets: ZADD, ZSCORE, ZREVRANGE, ZREVRANK

A Redis sorted set is the data structure a leaderboard wants. Each entry is a `(member, score)` pair, where `member` is a unique string (we'll use the user ID) and `score` is a `float`. Redis keeps the members ordered by score automatically, so reading "the top 10" is just reading the first 10 entries in the right direction.

The four commands you will use today:

```
ZADD  board:default 1500 user:42        # write user:42's score as 1500
ZSCORE board:default user:42            # read user:42's current score → "1500"
ZREVRANGE board:default 0 9 WITHSCORES  # top 10 (highest score first), with scores
ZREVRANK  board:default user:42         # user:42's 0-based rank, highest = 0
```

`ZRANGE` orders ascending, `ZREVRANGE` orders descending. For a leaderboard "higher score = better rank", you want the `REV` versions. Rank is zero-indexed: the top player has rank 0, second place has rank 1, etc. `WITHSCORES` doubles the result list so each member is followed by its score — `redis-py` returns those as a list of `(member, score)` tuples when you pass `withscores=True`.

The companion command `ZRANGEBYSCORE`/`ZREVRANGEBYSCORE` lets you slice by score *value* instead of rank ("everyone scoring between 1000 and 2000") — handy for tier rewards.

The one practical fact for today: `ZADD` to write, `ZREVRANGE 0 N-1 WITHSCORES` for top-N, `ZREVRANK` to find a specific user's position.

*Reference: <https://redis.io/commands/?group=sorted-set>*

### O(log N) Operations for Leaderboards

The reason sorted sets are the right primitive is that every operation a leaderboard needs is `O(log N)` or better. Internally Redis stores them as a *skiplist* (a probabilistic balanced tree) plus a hash map from member to score. The skiplist lets you walk to position K in `O(log N)` jumps; the hash map lets you find a specific member's score in `O(1)`.

| Operation | Complexity |
|---|---|
| `ZADD` (insert/update one member) | `O(log N)` |
| `ZSCORE` (lookup score of one member) | `O(1)` |
| `ZREVRANK` (lookup rank of one member) | `O(log N)` |
| `ZREVRANGE 0 K-1` (top K) | `O(log N + K)` |

Compare that with the equivalent in Postgres: a `SELECT ... ORDER BY score DESC LIMIT 10` over a million-row table needs an index walk (good) but every score *update* triggers an index maintenance write (less good), and computing "rank of user X" requires a window function or a count, which is `O(N)` in the worst case. Redis with a sorted set holds the answer pre-computed.

The trade-off: the sorted set is just an ordered list of `(member, score)`. It does not store display name, country, avatar URL, anything else. For those you JOIN against Postgres after Redis tells you "these 10 user IDs are the top 10". That is the standard split: Redis ranks, Postgres describes.

The one practical fact for today: use Redis for ranks/scores, Postgres for display attributes; do not duplicate the user table into Redis.

*Reference: <https://redis.io/docs/data-types/sorted-sets/>*

### Best-Score Semantics with ZADD GT

A naive `ZADD board:default 1200 user:42` overwrites whatever score user:42 had before — even if their old score was higher. That is wrong for a "best score" leaderboard: a player should never *lose* rank by submitting a worse run.

`ZADD` takes flags that control when the write happens:

- `GT` — write only if new score is **G**reater **T**han the existing score (or the member is new).
- `LT` — write only if new score is **L**ess **T**han existing (use this for golf-style "lower is better" boards).
- `NX` — write only if the member does **N**ot e**X**ist (first submission wins).
- `XX` — write only if member already e**X**ists (no first-time inserts).

For our standard "higher is better" board:

```python
await redis.zadd("board:default", {"user:42": new_score}, gt=True)
```

If user:42 had 1500 and submits 1200, this is a no-op. If they submit 1700, their score becomes 1700. No race condition between "read current → compare → write" because Redis evaluates the GT atomically inside the single `ZADD` call.

For a "lower is better" leaderboard (lap times in a racing game), use `lt=True`. For a typed-Pythonic guard, define a small `submit_score` wrapper so callers cannot forget the flag.

The one practical fact for today: every score write must use `gt=True` (or `lt=True` if low-is-good); never plain `ZADD` for a "best of" board.

*Reference: <https://redis.io/commands/zadd/>*

### Score-Encoding Tiebreakers (Overview)

Two players with the same score should ideally rank by *who got there first* — earlier submission wins. Sorted sets order by `score` first; when scores tie, they fall back to lexicographic order of the member string. Member is the user ID, so ties resolve by user ID alphabetically — meaningless for a leaderboard.

The standard trick is to *encode the timestamp into the score* so ties resolve naturally. A `float64` has 53 bits of integer precision, which is plenty of room to pack `(score, ts)` into one number. One approach for "higher score, earlier-time wins":

```
encoded = score * 1e10 - ts_seconds_since_epoch
```

`score * 1e10` shifts the score into the high digits; subtracting `ts` gives newer timestamps a *lower* nudge, so an earlier-submitted equal score ranks higher. To display the score back to users, you `ZSCORE` and divide out: `display_score = round(encoded / 1e10)`.

This adds bookkeeping (you must encode on write and decode on read) and a sharp edge: `1e10` is too small if your scores can exceed `~9 * 10^7`, and too large if your scores have meaningful precision below 1. Pick the multiplier to match your actual score range.

For today, **we will not use this trick** — we will accept that ties resolve by user ID. Just know the technique exists; you will reach for it the day a designer asks "why did equal scores sort weirdly?".

The one practical fact for today: ties are imperfect; if it bothers anyone, the fix is encoding `(score, ts)` into one float, but we are skipping it for now.

*Reference: <https://redis.io/docs/data-types/sorted-sets/#lexicographical-ordering>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run Redis leaderboards in real game backends — not a second teaching pass on the theory above.

- **Every "best score" write uses `ZADD ... GT=True` (or `LT=True` for golf-style boards) — never plain `ZADD`.** Plain `ZADD` happily overwrites a 9000 with a 100. Wrap submission in `submit_score(board, user, score)` so callers cannot forget the flag, and unit-test the no-op path explicitly.
- **Redis ranks; Postgres describes — never duplicate the user table into Redis.** The sorted set holds `(user_id, score)` and nothing else. Top-N response is built by `ZREVRANGE` then one batched PG `SELECT id, display_name WHERE id = ANY(:ids)`. Duplicating fields into Redis is how `display_name` goes stale after a rename.
- **Member = internal `user_id` (the bigint), not `firebase_uid`.** External IDs change (Firebase project swap, vendor migration); the internal integer is stable for the life of the row. Keying the leaderboard on the unstable string is how you discover a backfill nightmare two years in.
- **Clamp `n` (top-N) and `window` (around-me) at the handler — `min(n, 100)`, `min(window, 25)`.** Without a cap, a `?n=1000000` request copies a million-entry list across the network on every retry. Document the cap; return the clamped value in the response so clients can detect it.
- **Score-encoded tiebreakers only when a designer complains.** The `score*1e10 - ts` trick adds bookkeeping at every read/write boundary; until ties cause a real UX issue, alphabetical-by-user-id is good enough. When you do reach for it, write a single `encode_score`/`decode_score` pair and *only* use those — half-encoded scores in Redis is a multi-hour debug.

## Exercises

### 1. Reproduce — Submit and top-N
- **Task:** Implement `submit` (uses `ZADD GT key score member`) and `top` (uses `ZREVRANGE ... WITHSCORES`). Member is the internal `user_id`. Return display names by JOINing with PG (one query per call).
- **Definition of Done:** Submitting 5 scores then GETting top-3 returns the correct ranking.
- **Acceptance Criteria:**
  - [ ] Lower score for an existing user does NOT replace their higher score (GT flag works).
  - [ ] `top` response has `[{rank, user_id, display_name, score}, ...]`.
  - [ ] `n` query param is clamped to a max (e.g., 100) to prevent abuse.

### 2. Reapply — Around-me
- **Task:** Implement `around-me` using `ZREVRANK` to find user position, then `ZREVRANGE` over the window.
- **Definition of Done:** With 50 scores submitted, around-me with window 5 returns 11 entries centered on the caller.
- **Acceptance Criteria:**
  - [ ] Returns user's actual rank in the response.
  - [ ] If user not on the board, returns 404 or empty list (decide and document).
  - [ ] Window clamped (e.g., max 25 either side).

## Self-Check

- `redis-cli ZRANGE leaderboard:default 0 -1 WITHSCORES` matches what your endpoint returns.
