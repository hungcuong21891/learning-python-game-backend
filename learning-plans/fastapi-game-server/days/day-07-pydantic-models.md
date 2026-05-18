# Day 07 — Path/Query/Body Params and Pydantic Models

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 06 — FastAPI First App](./day-06-fastapi-first-app.md) · Next: [Day 08 — DI, Middleware, Project Structure](./day-08-di-middleware-routers.md)

**Phase:** 2 — FastAPI & Backend Core

**Measurable goal:** Build `POST /scores` that accepts a Pydantic-validated `ScoreIn`, returns a `ScoreOut`, and rejects bad input with a clear 422 error.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Path Params, Query Params, Request Body

An HTTP request carries three places where the client can hand you data, and FastAPI maps each to a function parameter by looking at where you put it. *Path parameters* are interpolated into the URL itself: `GET /users/42` puts `42` in the path. *Query parameters* are the `?key=value` pairs after the URL: `GET /users?active=true`. The *request body* is the JSON (or form, or raw bytes) sent in `POST` / `PUT` / `PATCH` calls.

In ASP.NET Core you'd reach for `[FromRoute]`, `[FromQuery]`, `[FromBody]` attributes. FastAPI does the same job with much less ceremony — it infers the source from the parameter type and from where the name appears in the route string:

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class ScoreIn(BaseModel):
    player_name: str
    value: int

@app.post("/scores")
def create_score(score: ScoreIn):              # body — Pydantic model => JSON body
    return {"ok": True}

@app.get("/scores/{score_id}")
def get_score(score_id: int, include_meta: bool = False):
    # score_id matches {score_id} in the path -> path param
    # include_meta is a plain typed param with default -> query param
    return {"id": score_id, "meta_included": include_meta}
```

The rule is simple: if the name appears between braces in the route, it's a path param; if the type is a Pydantic model, it's the body; otherwise it's a query param. FastAPI converts and validates against the type hint before your function runs — you never write parsing code.

The one practical fact for today: the *type hint* and the *route string* together tell FastAPI where to pull each argument from. You only fight this when you mistype the name in the route string.

*Reference: <https://fastapi.tiangolo.com/tutorial/path-params/>*

### Pydantic v2 Models and `Field(...)`

Pydantic is a runtime data-validation library. A Pydantic *model* is a class that inherits from `BaseModel` and declares typed fields. When you instantiate it from a `dict` (or FastAPI parses one out of a JSON body for you), Pydantic enforces the types — converting where reasonable, raising `ValidationError` where not. Coming from C# this is closest to a DTO with `[Required]`, `[Range]`, `[StringLength]` attributes baked in, except the validation runs every time, not just under MVC model binding.

`Field(...)` is the way you attach extra constraints and metadata to a field. The first positional argument is the default value (use `...` — literally three dots — to mean "no default, required"). Keyword arguments are constraints:

```python
from pydantic import BaseModel, Field

class ScoreIn(BaseModel):
    player_name: str = Field(..., min_length=1, max_length=32)
    value: int = Field(..., ge=0, le=10_000_000)        # ge = "greater or equal"
    note: str | None = Field(default=None, max_length=200)
```

If a request comes in with `value: -5`, Pydantic refuses to construct the object and FastAPI returns 422 with a JSON body that names `value` and the failing rule. You did not write a single `if value < 0` check.

Pydantic v2 (the version we use) is a near-total rewrite of v1 in Rust internals — it is roughly 5× faster and has slightly different APIs. If you find a tutorial using `class Config:` or `.dict()`, that's v1; v2 uses `model_config = ConfigDict(...)` and `.model_dump()`. Always check the version.

The one practical fact for today: declare the constraints inside the model with `Field(...)`; let Pydantic raise; let FastAPI translate to 422.

*Reference: <https://docs.pydantic.dev/latest/concepts/models/>*

### Request vs Response Model Split (`ScoreIn` vs `ScoreOut`)

A common beginner mistake is using one model for both incoming requests and outgoing responses. They have different shapes. The request omits server-generated fields (`id`, `created_at`); the response includes them. The request might accept fields you should *never* echo back (a password, a raw token); the response might include fields the client may not write (an internal status flag).

The clean pattern is two models — conventionally named `XIn` (or `XCreate`) and `XOut` (or `XRead`):

```python
from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field

class ScoreIn(BaseModel):
    player_name: str = Field(..., min_length=1, max_length=32)
    value: int = Field(..., ge=0)

class ScoreOut(BaseModel):
    id: UUID
    player_name: str
    value: int
    accepted_at: datetime

@app.post("/scores", response_model=ScoreOut, status_code=201)
def create_score(score: ScoreIn) -> ScoreOut:
    return ScoreOut(
        id=uuid4(),
        player_name=score.player_name,
        value=score.value,
        accepted_at=datetime.now(UTC),
    )
```

The `response_model=ScoreOut` argument tells FastAPI to *filter* whatever you return through `ScoreOut` before serializing — extra fields drop, missing required fields raise. This is your contract: what goes in is `ScoreIn`, what comes out is `ScoreOut`, neither leaks into the other.

The one practical fact for today: split your schemas. The day you accidentally return a hashed password to a client because you reused one model is the day you wish you had.

*Reference: <https://fastapi.tiangolo.com/tutorial/extra-models/>*

### 422 vs 400, and When Each Fires

HTTP has two "client did something wrong" codes that look interchangeable but mean different things. **400 Bad Request** is the generic "your request is malformed in some way I'm not going to be specific about". **422 Unprocessable Entity** is the more precise "your request was syntactically fine but semantically failed validation".

FastAPI uses 422 by default for *every* Pydantic validation failure. If `value` is missing, wrong type, or violates a `Field(ge=0)` constraint, you get 422 with a body like:

```json
{
  "detail": [
    {
      "type": "greater_than_equal",
      "loc": ["body", "value"],
      "msg": "Input should be greater than or equal to 0",
      "input": -5
    }
  ]
}
```

That `loc` array tells the client *exactly* which field failed and where it came from (`body`, `query`, `path`). You almost never need to override this. Reach for 400 only when validation passed but a *business rule* you check by hand failed (e.g. "score submitted for an inactive tournament") and even then 409 or 422 is often a better fit.

The one practical fact for today: trust 422. Don't catch `ValidationError` to "improve" the error — the default response is already excellent and the client tooling expects it.

*Reference: <https://fastapi.tiangolo.com/tutorial/handling-errors/>*

### Status Code Customization

A successful `POST` that creates a resource should return **201 Created**, not 200. A successful `DELETE` with no body should return **204 No Content**. FastAPI defaults to 200, so you opt into the right code on each route:

```python
from fastapi import status

@app.post("/scores", response_model=ScoreOut, status_code=status.HTTP_201_CREATED)
def create_score(score: ScoreIn) -> ScoreOut:
    ...

@app.delete("/scores/{score_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_score(score_id: UUID) -> None:
    ...
```

The `status` module gives you named constants (`HTTP_201_CREATED`, `HTTP_409_CONFLICT`, etc.) — slightly more readable than the raw integers, but the integers work too. For *error* responses inside a function body, raise `HTTPException(status_code=404, detail="not found")` — that bypasses the function's declared status code and returns the exception's instead.

The one practical fact for today: declare `status_code=201` on `POST` create endpoints. Swagger picks it up and your client sees the right code.

*Reference: <https://fastapi.tiangolo.com/tutorial/response-status-code/>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run input/output modelling in real FastAPI services — not a second teaching pass on the theory above.

- **Always split request and response models — `XIn` and `XOut`, not one shared `X`.** The day you reuse one model is the day you accidentally accept `id` from a client or echo a hashed password back. The split is two extra classes and zero ongoing cost.
- **Push every constraint you can into `Field(...)`; never validate in the handler body.** `Field(ge=0, max_length=32)` runs before your code, returns a structured 422, and shows up in `/docs`. Hand-rolled `if value < 0: raise HTTPException(400)` does none of those things and rots.
- **Trust the default 422 — don't catch `ValidationError` to "improve" the message.** Pydantic's 422 body names the failing field path, the rule, and the input. Client tooling (form libraries, SDK generators) all expect that shape. Customising it is a downgrade dressed up as polish.
- **`status_code=201` on every create POST, `204` on every body-less DELETE, full stop.** FastAPI defaults to 200 because it has to; you shouldn't. The right code is a contract that survives even when the body changes shape.
- **Use `UUID` (or DB-side `serial`/`bigserial`) for resource IDs, not `int` you control.** UUIDs let you generate IDs client-side or in code without a DB round-trip and make logs unguessable; PK serials are fine when IDs never leak. Picking `int` because it's shorter is a regret you'll pay back with a migration.

## Exercises

### 1. Reproduce — Score endpoint
- **Task:** Define `ScoreIn(player_name: str, value: int)` and `ScoreOut(id: str, player_name: str, value: int, accepted_at: datetime)`. Implement `POST /scores` returning a `ScoreOut` with a generated UUID and current timestamp.
- **Definition of Done:** Posting `{"player_name": "alice", "value": 100}` returns the expected shape with HTTP 201.
- **Acceptance Criteria:**
  - [ ] `ScoreIn.value` is constrained to `>= 0` via `Field(ge=0)`.
  - [ ] `ScoreIn.player_name` has `min_length=1, max_length=32`.
  - [ ] Posting `value: -5` returns HTTP 422 with a body explaining the constraint.
  - [ ] Endpoint declares `status_code=201`.

### 2. Reapply — Path and query params
- **Task:** Add `GET /scores/{score_id}?include_meta=false` that returns a stub response (no DB yet), demonstrating both a path param (`score_id: UUID`) and a query param with default.
- **Definition of Done:** Calling `/scores/<some-uuid>?include_meta=true` returns a JSON with `meta` populated; without the flag, no `meta` key.
- **Acceptance Criteria:**
  - [ ] FastAPI rejects `/scores/not-a-uuid` with 422.
  - [ ] Query param defaults to `False`.
  - [ ] Response model differs based on flag (use `model_dump(exclude_none=True)` or two response models).

## Self-Check

- In `/docs`, the request body example should be auto-populated. The error response on bad input should name the failing field.
