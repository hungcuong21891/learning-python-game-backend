# Day 18 — Save Storage Validation and Conflict Handling

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 17 — Save Storage Data Model and CRUD](./day-17-save-storage.md) · Next: [Day 19 — Server Time Endpoint and Replay Protection](./day-19-server-time-replay.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** Add optimistic-concurrency to `PUT /me/save` via `If-Match` header carrying the current version; mismatched version returns 409.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Optimistic Concurrency Control

There are two strategies for "two writers, one row":

- **Pessimistic locking.** Writer A takes a lock on the row before reading; writer B waits. Correct, simple to reason about, terrible for HTTP — there is no connection persistence between the read and the write, so you'd need a server-side lock that survives the gap (database row lock + advisory lock + retry queue). Heavyweight.
- **Optimistic concurrency control (OCC).** Don't lock. Stamp every row with a *version*. Each writer says "I read version 3 — please update only if it's still 3". If someone got there first, the row is now version 4 and the writer is told to abort, fetch the latest, merge, and retry.

OCC fits HTTP perfectly because each request is independent. The "lock" is just a number traveling in a header. Compare to optimistic concurrency in your day job: it's the same pattern as Unity-style "I read the prefab at revision X, only commit my change if it's still at X" or `git push --force-with-lease`.

The key invariant: a successful write *increments* the version. Reads expose the current version. Writes carry the version they read. Mismatch → 409 Conflict, body explains "you had v3, current is v5, please re-fetch and merge".

```
Client A reads v3 ─┐
                   ├─ A PUT with version=3, server has v3 → write, now v4. 200.
Client B reads v3 ─┘
B PUT with version=3, server now has v4 → 409 Conflict.
B re-reads v4, merges its changes locally, PUT with version=4 → write, now v5. 200.
```

The one practical fact for today: OCC is "version goes in, version comes back, mismatched version = 409"; no locks involved.

*Reference: <https://en.wikipedia.org/wiki/Optimistic_concurrency_control>*

### HTTP `If-Match` and `ETag`

HTTP has a built-in vocabulary for OCC. You don't invent your own headers; you use the standard ones.

- **`ETag`** — the server's response header on a `GET`. It is an opaque string that uniquely identifies *this version* of the resource. Format is a quoted token: `ETag: "v3"` or `ETag: "W/abc123"` (the `W/` prefix marks a "weak" tag — equal-but-not-byte-identical). For a versioned save, `ETag: "v3"` works fine.
- **`If-Match`** — the client's request header on a subsequent `PUT`/`DELETE`. It says "only perform this write if the resource's current ETag matches one of these". Server checks; mismatch returns **412 Precondition Failed** by RFC, but **409 Conflict** is the more common application-level choice when the resource exists and the version simply moved on. We will use 409 to signal "save was overwritten by another device, fetch and retry".

```
GET /me/save
HTTP/1.1 200 OK
ETag: "v3"
{"hp": 100, "level": 5}

PUT /me/save
If-Match: "v3"
{"hp": 95, "level": 5}
HTTP/1.1 200 OK
ETag: "v4"
```

Two design choices we make:
- **`If-Match` is optional.** If the client omits it, we do a blind write. This keeps backward compatibility and keeps the simple "just upload" path working for clients that don't care about conflicts.
- **`If-Match: "v3"` against current `v5` returns 409.** The DB version does not advance. The response body should include the current version so the client can re-fetch.

The one practical fact for today: `ETag` on responses, `If-Match` on writes; absent → blind write, present and matching → write and bump, present and mismatched → 409 with no DB change.

*Reference: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/If-Match>*

### Why This Matters for Multi-Device Games

Consider the realistic scenario: one user, two devices. Phone is signed in, tablet is signed in, both have local save copies from yesterday's `v3`. Tonight:

1. **Tablet** plays for an hour, ends at `v4` (level 6, 200 gold). Uploads `v4`.
2. **Phone** plays for ten minutes, ends at "v4 from its perspective" (level 5, 50 gold). It still thinks the server is at v3. Uploads with `If-Match: "v3"`.

Without OCC, the phone's `v4` clobbers the tablet's `v4`, and the user loses the level-6 progress. They will not be happy. With OCC, the phone gets a 409, the client knows to either:
- Re-download the server save and prefer it ("server wins"),
- Re-download and run a local merge ("merge resolution"), or
- Show a UI to the user and let them choose.

The 409 is the *trigger* for the client to do something smarter than blind overwrite. Without it, every multi-device user is one bad timing window away from data loss. This is also why blind PUTs aren't *wrong* — they're just "I am the only writer; conflict is impossible". For a single-device casual game, that's true. For anything cross-device, OCC is mandatory.

You as a Unity dev have probably seen this when two team members opened the same prefab at the same time. Same mechanic.

The one practical fact for today: a 409 isn't an error to log-and-ignore — it is a signal that the client must merge or surface the conflict to the user.

*Reference: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/409>*

### Pydantic Input Validation for Save Shape

So far we have been treating the save payload as an opaque blob (`dict[str, Any]`). That is the right call for "I don't know yet what the game stores, I just want to round-trip it." Once your game settles, you usually want to enforce *shape*: the save must have a `level: int` between 1 and 99, an `inventory` array of at most 200 items, etc.

Pydantic v2 makes this trivial. Define a model and FastAPI validates the request body against it, returning a 422 with a helpful error structure if it fails:

```python
from pydantic import BaseModel, Field, conlist

class InventoryItem(BaseModel):
    item_id: str
    qty: int = Field(ge=0, le=999)

class SavePayload(BaseModel):
    level: int = Field(ge=1, le=99)
    gold: int = Field(ge=0)
    inventory: list[InventoryItem] = Field(default_factory=list, max_length=200)

@app.put("/me/save")
async def put_save(body: SavePayload, ...):
    payload_dict = body.model_dump()
    ...
```

You get rejected garbage at the edge of your service for free. Compare to handling it in C# with `[Range]` and `[MaxLength]` attributes plus `ModelState.IsValid` — Pydantic does the same job with less ceremony and richer error messages.

For today's exercise we are still leaning on `dict[str, Any]` because the focus is conflict handling. But if you want to add validation now, just swap the body type — everything else (DB column, ETag, If-Match check) stays identical.

The one practical fact for today: replacing `dict[str, Any]` with a typed `BaseModel` gives you input validation with no extra plumbing; the upsert logic doesn't change.

*Reference: <https://docs.pydantic.dev/latest/concepts/validators/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run optimistic-concurrency saves in real game backends — not a second teaching pass on the theory above.

- **OCC, not row locks — HTTP has no place for a held lock.** A row lock spans a single DB transaction; HTTP requests don't. Any "lock the row while the client thinks" design ends in distributed-lock hell. Stamp a version, check it on write, return 409 on mismatch; that's the whole pattern.
- **`If-Match` optional on PUT — absent means blind write, present means checked write.** Force every client to send it and you break the curl/Swagger debug workflow on day one. Let the boring single-device path stay simple; let the multi-device path opt into safety.
- **Mismatched version → 409 with the current version in the body, never 412.** Strict-RFC says 412; the rest of the industry returns 409 for "your write was based on a stale view of the resource". Pick 409 and document the rule; clients write retry logic against `if status == 409: refetch_and_merge()`.
- **Never silently increment the version on a failed precondition.** A 409 must leave the DB unchanged. The natural shape is `UPDATE ... WHERE version = :expected RETURNING version` and a 409 when `rowcount == 0`; do *not* run a follow-up unconditional update "to be safe".
- **Swap `dict[str, Any]` for a typed Pydantic model the moment shape stabilises.** OCC is correct without it, but the typed model gives you free 422s on garbage payloads. Switching later is one line in the handler signature; everything downstream (column, ETag, If-Match) stays identical.

## Exercises

### 1. Reproduce — Add ETag/If-Match to save
- **Task:** `GET /me/save` now sets `ETag: "v<version>"`. `PUT /me/save` accepts optional `If-Match`. Missing `If-Match` → blind write (back-compat). Present and matching → write. Mismatched → 409.
- **Definition of Done:** All three behaviors verified manually in Swagger.
- **Acceptance Criteria:**
  - [ ] ETag header on GET is `"v3"`-style (quoted).
  - [ ] PUT with `If-Match: "v3"` against version 3 succeeds, returns version 4.
  - [ ] PUT with `If-Match: "v3"` against version 5 returns 409.

### 2. Reapply — Pytest cases for the three branches
- **Task:** One test per branch.
- **Definition of Done:** All three pass.
- **Acceptance Criteria:**
  - [ ] Tests assert response status AND that DB version did not advance on conflict.
  - [ ] No flakiness on repeated runs (`pytest -q --count=5` if you install `pytest-repeat`, optional).

## Self-Check

- Open two browser tabs at Swagger, simulate two devices, force a conflict.
