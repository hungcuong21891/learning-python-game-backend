# Day 16 — Map Firebase UID to Internal User Record

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 15 — Verify Firebase ID Tokens](./day-15-firebase-token-verify.md) · Next: [Day 17 — Save Storage Data Model and CRUD](./day-17-save-storage.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** Implement a `current_user` dependency that takes the verified Firebase claims and returns the corresponding internal `User` row, creating it on first sign-in (just-in-time provisioning).

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Just-in-Time User Provisioning

"Provisioning" is enterprise-speak for "creating the user record in your system". You have two strategies:

- **Up-front provisioning.** When a user signs up, the client posts to `/register`, your server creates a row, then the user signs in. Two round trips, two failure modes (signup succeeds but signin fails, or vice versa), one extra endpoint to maintain.
- **Just-in-time (JIT) provisioning.** No `/register` endpoint exists. The very first time a verified Firebase user hits *any* protected endpoint, your server says "I've never seen this UID before — make a row right now and continue". Subsequent calls just look up the existing row.

JIT is the right default with Firebase because Firebase already owns the registration flow. Your server cannot meaningfully gate it — by the time you see a valid token, Firebase has already accepted the user. Asking the user to also `POST /register` is busywork.

The pattern is one function, often called `get_or_create_by_firebase`, called inside the `current_user` dependency. The first call inserts; every later call selects. From the endpoint's perspective, `current_user` is always there.

The one practical fact for today: there is no `/register` endpoint in this design — the *first protected request* triggers the user-row creation, transparently.

*Reference: <https://www.okta.com/identity-101/just-in-time-provisioning/>*

### Why Keep an Internal User Table at All

Coming from Unity-with-PlayFab or Firebase-as-a-whole-backend, you might ask: if Firebase already has `users.uid`, `users.email`, `users.displayName`, why am I duplicating it in Postgres?

Three reasons:

1. **Foreign keys.** Game data — saves, scores, friendships, inventories — has to point at *something*. `user_saves.user_id REFERENCES users(id) ON DELETE CASCADE` is a constraint Postgres enforces. You cannot foreign-key into Firebase. Without an internal user table, every JOIN goes through application code.
2. **Domain fields.** You want columns Firebase doesn't store: `created_at_in_our_system`, `total_score_cached`, `is_banned`, `last_seen_at`, `tier`. Adding random columns to Firebase user records isn't a thing; adding columns to your `users` table is one Alembic migration.
3. **Performance.** A JOIN to a local table is microseconds; a call to Firebase Admin to look up a user is a network hop. Cache the identity locally; verify Firebase tokens for *authentication*, but use your own table for *everything else*.

The internal `User` row is keyed by an internal `id` (your bigint primary key) with a unique `firebase_uid` column linking back to Firebase. Endpoints return your internal id; foreign keys use your internal id; only the auth dependency layer knows about `firebase_uid`.

The one practical fact for today: the internal `users` table is the anchor for foreign keys; `firebase_uid` is just a unique secondary lookup column.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/relationship_api.html>*

### Race Conditions on First Sign-in

JIT has a subtle race. Consider: a user opens your game on phone *and* tablet at the exact same instant, both clients fire a `GET /me` simultaneously, both reach your server before either has finished. Two concurrent requests, both checked "does a row exist for this UID? — no". Both try to insert. One wins; the other crashes with `IntegrityError` because `firebase_uid` is `UNIQUE`.

You cannot eliminate the race by checking-then-inserting in application code, no matter how many `await session.execute(select(...))` you sprinkle in. The check and the insert are separate statements; another transaction can sneak between them. (This is true in C# / Java with SQL too — same fundamental concurrency problem.)

The robust pattern: **rely on the database's unique constraint, then handle the conflict.**

```python
async def get_or_create_by_firebase(
    session: AsyncSession,
    firebase_uid: str,
    display_name: str,
) -> User:
    # Fast path: row already exists.
    existing = await session.scalar(
        select(User).where(User.firebase_uid == firebase_uid)
    )
    if existing is not None:
        return existing

    user = User(firebase_uid=firebase_uid, display_name=display_name)
    session.add(user)
    try:
        await session.commit()
        return user
    except IntegrityError:
        # Another request inserted concurrently. Rollback and re-fetch.
        await session.rollback()
        return await session.scalar(
            select(User).where(User.firebase_uid == firebase_uid)
        )
```

Without the `UNIQUE` constraint on `firebase_uid`, you would silently end up with two `User` rows for the same person — and every later FK relationship would split between them. The constraint plus the `try/except` is correct *because* the constraint is what guarantees uniqueness, not the check.

The one practical fact for today: define `UNIQUE` on `firebase_uid` in the migration; treat `IntegrityError` as "someone beat me to it, re-select".

*Reference: <https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT>*

### Get-or-Create in Async SQLAlchemy

Two more SQLAlchemy-specific notes for the async version of this pattern:

**Use `session.scalar`, not `session.execute(...).scalar_one_or_none()` chains.** In SQLAlchemy 2.0, `scalar()` is the sugar that returns the single column value (or `None`) directly, exactly what you want for a unique-key lookup.

```python
user = await session.scalar(select(User).where(User.firebase_uid == uid))
```

**Be aware of session scope.** The `current_user` dependency runs inside the request scope; the session is the per-request session yielded by `get_db`. After `await session.commit()` the `User` instance has its DB-generated `id` populated, so you can return it to the endpoint and access `user.id` safely.

**Do not retry forever.** If the `IntegrityError` handler also fails to find the row, something deeper is broken (the constraint isn't actually unique, or the second select hit a replica with replication lag). Bubble up after one retry — silent infinite loops are worse than a 500.

**Postgres has an alternative**: `INSERT ... ON CONFLICT (firebase_uid) DO NOTHING RETURNING id`, then a follow-up `SELECT` if `RETURNING` was empty. It's one round trip in the happy path versus two. Worth knowing exists; for today's exercise the try/except is clearer.

The one practical fact for today: `await session.scalar(select(User).where(...))` is the canonical async lookup; pair it with `try/except IntegrityError` for the create-on-miss path.

*Reference: <https://docs.sqlalchemy.org/en/20/orm/queryguide/select.html>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run JIT user provisioning in real FastAPI services — not a second teaching pass on the theory above.

- **JIT, not `/register` — let the first protected request mint the row.** Firebase already owns sign-up; a separate `/register` step is busywork that doubles failure modes (signup-without-signin, signin-without-signup). The auth dependency is the only place that ever needs to know.
- **`UNIQUE` on `firebase_uid` is the contract; the `IntegrityError` retry is just the polite handler.** Without the constraint, no amount of `select`-then-`insert` is safe against concurrent first sign-ins. The DB is the only thing that survives the race.
- **One retry on `IntegrityError`, then bubble up — never loop forever.** If the second `SELECT` after a conflict also fails, something is wrong (constraint missing, replica lag, ORM state corruption). Silent retry loops turn into "the worker pegs CPU at 100%" outage reports; one retry + raise gives you an actionable 500.
- **Internal `id` is your foreign-key anchor; `firebase_uid` is just a unique secondary lookup.** Every game-data table FKs to `users.id`, never to `firebase_uid`. Strings change (Firebase project migration, vendor swap); the internal integer doesn't.
- **`session.scalar(select(...))` for unique-key lookups — drop the `.execute(...).scalar_one_or_none()` chain.** It's the same query, shorter to write and read. Reserve `execute` for cases where you actually need the `Result` object (multi-column reads, scalars from arbitrary expressions).

## Exercises

### 1. Reproduce — get_or_create_user
- **Task:** In `app/repos/users.py`, add `async def get_or_create_by_firebase(firebase_uid: str, display_name: str)`. Use it in a new dependency `current_user` that wraps `current_firebase_user`.
- **Definition of Done:** First call to a protected endpoint creates the user row; subsequent calls reuse it.
- **Acceptance Criteria:**
  - [ ] Returns the internal `User` ORM instance, not the Firebase claims.
  - [ ] On race, second creator catches `IntegrityError` and re-fetches.
  - [ ] `display_name` defaults from claim `name` or claim `email` if `name` missing.

### 2. Reapply — GET /me
- **Task:** Add `GET /me` returning the internal user (id, firebase_uid, display_name, created_at).
- **Definition of Done:** Endpoint returns internal user.
- **Acceptance Criteria:**
  - [ ] Calling twice never creates duplicate rows (assert via `SELECT count(*)`).
  - [ ] Response shape uses a Pydantic `UserOut`, not the raw ORM object.

## Self-Check

- Sign in with Google for the first time. Hit `/me`. The display name should be your Google account name.
