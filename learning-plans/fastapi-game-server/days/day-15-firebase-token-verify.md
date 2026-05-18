# Day 15 — Verify Firebase ID Tokens in FastAPI

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 14 — Firebase Auth Setup and Admin SDK](./day-14-firebase-auth-setup.md) · Next: [Day 16 — Map Firebase UID to Internal User Record](./day-16-user-provisioning.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** Implement a `current_firebase_user` dependency that extracts a bearer token, calls `firebase_admin.auth.verify_id_token`, and returns the decoded claims. Apply it to a protected endpoint.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### `auth.verify_id_token(id_token)` Semantics

`firebase_admin.auth.verify_id_token(token)` is the workhorse. You feed it the raw JWT string, and it does five checks before returning:

1. **Signature** — Decodes the header, finds the `kid` (key id), looks up Google's matching public key (cached locally; refreshed periodically), and confirms the RSA signature over `header.payload` is valid. If anyone tampered with even one byte of the payload, this fails.
2. **Expiry (`exp`)** — Rejects if the token expired (default lifetime is 1 hour from issuance).
3. **Issued-at (`iat`)** — Rejects if `iat` is in the future (clock-skew protection).
4. **Issuer (`iss`)** — Must be `https://securetoken.google.com/<your-project-id>`.
5. **Audience (`aud`)** — Must equal your Firebase project ID. This is what stops a token meant for "Project A" being replayed against "Project B".

If all five pass, you get back a dict of decoded claims:

```python
from firebase_admin import auth

claims = auth.verify_id_token(id_token)
# {
#   "uid": "abc123XYZ",
#   "email": "user@example.com",
#   "email_verified": True,
#   "firebase": {"sign_in_provider": "google.com", ...},
#   "iat": 1714000000,
#   "exp": 1714003600,
#   ...
# }
```

If any check fails it raises a subclass of `auth.InvalidIdTokenError` (or `ExpiredIdTokenError`, `RevokedIdTokenError`). Catch and convert to HTTP 401. The function is synchronous and CPU-only after the public-key cache is warm — no network call per request — so it is safe to call from inside an async endpoint without offloading to a thread.

The one practical fact for today: one function call covers signature, expiry, issuer, audience; you don't write any of that yourself.

*Reference: <https://firebase.google.com/docs/auth/admin/verify-id-tokens>*

### FastAPI Security Utility: `HTTPBearer`

FastAPI ships small "security utility" classes that do two jobs at once: they *parse* a credential out of an incoming request, and they *advertise* the auth scheme in the OpenAPI/Swagger UI so the "Authorize" button works. `HTTPBearer` is the one you want for "expect `Authorization: Bearer <token>`".

```python
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from firebase_admin import auth

bearer = HTTPBearer(auto_error=True)
app = FastAPI()

async def current_firebase_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer),
) -> dict:
    try:
        return auth.verify_id_token(creds.credentials)
    except auth.ExpiredIdTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired")
    except auth.InvalidIdTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")

@app.get("/me/firebase")
async def me(user: dict = Depends(current_firebase_user)):
    return user
```

`Depends(bearer)` extracts the header, splits the `Bearer ` prefix, and gives you `creds.credentials` (the raw JWT). With `auto_error=True`, a missing or malformed header auto-returns 403 from the FastAPI layer; flip to `auto_error=False` and you get `None` instead, useful when you want to standardize on 401.

Bonus: because `HTTPBearer` is a security utility, Swagger UI now renders an "Authorize" lock icon. Click it, paste a token, and Swagger appends the header to every "Try it out" request — invaluable for manual testing.

The one practical fact for today: `HTTPBearer` parses the header *and* documents the auth scheme; combine it with `Depends` to attach auth to any endpoint.

*Reference: <https://fastapi.tiangolo.com/tutorial/security/>*

### 401 vs 403

These two status codes get confused constantly. The distinction:

- **401 Unauthorized** — "I don't know who you are." The credential is missing, malformed, expired, or invalid. The fix is to provide a (valid) credential.
- **403 Forbidden** — "I know who you are; you can't do this." The credential is fine, but this user lacks permission for this resource. The fix is *not* to re-authenticate; it is to be a different/more-privileged user.

For our token verification dependency, every failure mode is 401:
- No `Authorization` header → 401.
- Header is `Bearer garbage` → 401.
- Header is `Bearer <expired-but-valid-shape JWT>` → 401.
- Header is `Bearer <valid token from a different Firebase project>` → 401.

Later, when you add per-resource ownership checks (e.g., "user A cannot delete user B's save"), *that* will be a 403 — token is valid, the user is just not allowed.

A subtle gotcha: FastAPI's `HTTPBearer(auto_error=True)` returns 403 by default for missing headers, which is technically wrong by RFC. Either flip `auto_error=False` and raise 401 yourself, or override the global handler. Most teams just live with the default; we will explicitly raise 401 in our dependency to keep semantics correct.

The one practical fact for today: token problems are 401; permission problems are 403; never the other way round.

*Reference: <https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/401>*

### Token Revocation and Common Error Cases

By default, `verify_id_token` does *not* check whether the token has been revoked. If a user signs out on device A, the token on device B keeps working until it naturally expires (up to 1 hour later). For most apps that's fine. For "the user's account was compromised, revoke immediately" scenarios, opt in:

```python
claims = auth.verify_id_token(token, check_revoked=True)
```

This adds a Firestore lookup per request to consult the user's `tokensValidAfterTime` — meaningful latency. Use it only on truly sensitive endpoints (account deletion, password change), not on every game-data request.

Errors you will see in practice and how to map them:

| Exception | What it means | Map to |
|-----------|---------------|--------|
| `ExpiredIdTokenError` | `exp` < now. Client should refresh and retry. | 401 |
| `RevokedIdTokenError` | `check_revoked=True` and user signed out. | 401 |
| `InvalidIdTokenError` | Bad signature, wrong issuer/audience, malformed JWT. | 401 |
| `CertificateFetchError` | SDK could not fetch Google public keys. Network issue. | 503 |
| `ValueError` from missing/empty token | You called verify with `""` or `None`. | 401 |

A useful pattern is one `try/except` that catches the *base* `auth.InvalidIdTokenError` (parent of expired/revoked/invalid), maps it to 401, and lets `CertificateFetchError` propagate to a 5xx.

Final gotcha: a malformed `Authorization` header (`Bearer` with no token, `Token xyz` instead of `Bearer xyz`) never reaches `verify_id_token` — `HTTPBearer` rejects it first. Test by sending a request with no header at all to make sure you handle that path too.

The one practical fact for today: `check_revoked=True` is opt-in and slow; map every `InvalidIdTokenError` subclass to 401.

*Reference: <https://firebase.google.com/docs/auth/admin/manage-sessions>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run Firebase ID-token verification in real FastAPI services — not a second teaching pass on the theory above.

- **One `current_firebase_user` dependency; every protected endpoint depends on it, never re-implements verification.** When the verification logic changes (you turn on `check_revoked`, you add custom claims), you want one place to edit. Inlining `verify_id_token` in each handler is how rotation becomes a multi-file PR.
- **Token problems → 401, permission problems → 403, every time.** Mixing them confuses clients (their retry/refresh logic branches on 401) and obscures audit logs. A junior who returns 403 for "no token" has accidentally told the client "stop retrying, you're not allowed", and the user gets stuck.
- **`check_revoked=True` is opt-in and expensive — use it only for sensitive operations.** It costs a Firestore read per request. Default to "off" for game-data endpoints; flip it on for password change, account deletion, anything that should refuse a stolen-but-recently-revoked token.
- **Catch the base `InvalidIdTokenError`, not just the specific subclasses.** New SDK versions add new subclasses; catching the parent future-proofs the handler. Let `CertificateFetchError` propagate to 503 — it's an upstream problem, not a client problem.
- **Test the unhappy paths explicitly: missing header, malformed header, expired token, wrong-project token.** "Valid token works" is the easy assertion. The bugs live in the 401 branches — that's where production tickets come from. Fixture a known-bad token for each case.

## Exercises

### 1. Reproduce — Firebase user dependency
- **Task:** In `app/auth/deps.py`, implement `async def current_firebase_user(creds = Depends(HTTPBearer())) -> dict` that verifies the token and returns claims. Add `GET /me/firebase` returning the claims.
- **Definition of Done:** Calling `/me/firebase` with a valid bearer token returns the user's claims; calling with no/invalid token returns 401.
- **Acceptance Criteria:**
  - [ ] No bearer header → 401.
  - [ ] Bearer with garbage token → 401.
  - [ ] Expired token → 401.
  - [ ] Endpoint is documented as requiring auth in Swagger.

### 2. Reapply — Test with a real ID token
- **Task:** From a tiny HTML page or `firebase` CLI, sign in with email/password and copy the ID token. Use it in Swagger's "Authorize" dialog and call `/me/firebase`.
- **Definition of Done:** Real claims appear (uid, email, sign_in_provider).
- **Acceptance Criteria:**
  - [ ] Learner sees their own UID in the response.
  - [ ] Learner can identify which claim names the provider (`firebase.sign_in_provider`).

## Self-Check

- Wait an hour, retry with the same token, observe expiry.
