# Day 14 — Firebase Auth Setup and Admin SDK

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 13 — Pytest + httpx Async Client](./day-13-pytest-httpx.md) · Next: [Day 15 — Verify Firebase ID Tokens](./day-15-firebase-token-verify.md)

**Phase:** 3 — Game Backend Features (Phase 3 starts here)

**Measurable goal:** Create a Firebase project with Email/Password, Google, and Facebook providers enabled. Verify your understanding of "what the client does" vs "what the server does" by drawing the auth flow.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Firebase Authentication Overview

Firebase Authentication is Google's hosted identity service. You hand it the user-management problem ("does this email/password match? did this Google account just authenticate?") and in return it gives the *client* a verifiable token saying "yes, this is user X". Your server's only job is to check that token. You never store passwords, never run an OAuth callback handler, never touch the Google or Facebook flow yourself.

The mental model that fits a Unity game best: Firebase is a *ticket issuer* and your FastAPI backend is a *ticket inspector*. The Unity client (or Web/iOS/Android client) talks directly to Firebase to get a ticket. Then it presents that ticket to your backend on every API call. Your backend verifies the ticket cryptographically and reads the username (uid) off it.

This split exists for one reason: hosting your own user database is a never-ending parade of attack surface and edge cases. Password reset emails, account-takeover protection, MFA, social provider quirks, GDPR delete-my-data — Firebase eats all of that for free, and you focus on game-specific data.

The one practical fact for today: in this architecture, your server does not authenticate users. It *verifies tokens that Firebase issued*. Two very different jobs.

*Reference: <https://firebase.google.com/docs/auth>*

### Sign-in Providers (Email, Google, Facebook)

A "provider" is a method Firebase will accept for proving identity. The three you will enable today:

- **Email/Password** — Firebase stores the bcrypt of the password and exposes a sign-in API. Useful for dev and for users who don't want a Google account.
- **Google** — A standard OAuth2 flow with Google as the identity provider. Firebase brokers it: the user signs into Google, Google returns an OAuth code, Firebase exchanges that for the user's Google profile, and Firebase mints a Firebase ID token wrapping that identity.
- **Facebook** — Same shape as Google but with Facebook as the OAuth provider. Requires registering a Facebook App and pasting its `app_id`/`app_secret` into the Firebase console; Firebase keeps those secrets, not your server.

All three are configured in the Firebase console. **None of them require any server-side code on your FastAPI side.** The Unity/web client uses the Firebase client SDK to drive the sign-in UI; Firebase handles every OAuth handshake; the result the client receives is always the same shape — a Firebase ID token. Your server cannot tell from the token whether the user signed in via Google or password except by reading the `firebase.sign_in_provider` claim.

The one practical fact for today: enabling a provider is a console-only operation; your FastAPI code never changes when you add a new provider.

*Reference: <https://firebase.google.com/docs/auth/web/google-signin>, <https://firebase.google.com/docs/auth/web/facebook-login>*

### ID Tokens (Short-lived JWTs)

A Firebase ID token is a *JWT* — a JSON Web Token. JWT is a three-part base64url-encoded string `header.payload.signature`, where the payload is JSON like `{"sub":"abc123","email":"a@b.com","exp":1714000000}` and the signature proves Firebase's private key signed that exact payload.

```
eyJhbGciOiJSUzI1NiIsImtpZCI6Ij...   <- header (alg, key id)
.eyJpc3MiOiJodHRwczovL3NlY3VyZX...   <- payload (claims, base64 JSON)
.SflKxwRJSMeKKF2QT4fwpMeJf36PO...    <- signature (RS256 over header+payload)
```

Two properties matter:
- **Short-lived.** Firebase ID tokens expire after **1 hour**. The client gets a long-lived *refresh token* alongside it and silently exchanges that for a fresh ID token in the background. Your server never sees the refresh token.
- **Self-contained and verifiable.** The signature is RSA — your server holds Google's *public* keys (the Admin SDK fetches and caches them automatically) and can verify that this token was minted by Firebase, without phoning home for every request. That's why JWT scales: verification is local arithmetic, not a network call.

The token's payload contains *claims*: `sub` / `user_id` / `uid` (the Firebase UID), `email`, `email_verified`, `name`, `picture`, `firebase.sign_in_provider`, `iat`, `exp`, `aud` (your project ID), `iss` (`https://securetoken.google.com/<project>`).

The one practical fact for today: the bearer token your client sends is a JWT signed by Google; you verify it locally with the Admin SDK; if it's expired or fake, verification raises and you return 401.

*Reference: <https://firebase.google.com/docs/auth/admin/verify-id-tokens>*

### Admin SDK Service Account Credentials

The Admin SDK is the *server-side* Firebase library (`firebase-admin` on PyPI). It can verify ID tokens, mint custom tokens, look up users, delete users — privileged operations the client SDK can't do. To prove your server is allowed to do those, the SDK needs a *service account*: a Google-internal robot identity scoped to your Firebase project.

In the Firebase console under Project Settings → Service Accounts, you click "Generate new private key" and Google hands you a JSON file:

```json
{
  "type": "service_account",
  "project_id": "my-game",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...",
  "client_email": "firebase-adminsdk-xxxxx@my-game.iam.gserviceaccount.com",
  ...
}
```

Treat this file like a database password. Anyone with it can do *anything* the Admin SDK can do — read every user, mint tokens for any UID, delete the project. Add the path to `.gitignore` immediately, store it in `secrets/` locally, and inject the path via env var (`FIREBASE_CREDENTIALS_PATH`) so production can mount the real one out-of-tree.

```python
import firebase_admin
from firebase_admin import credentials

cred = credentials.Certificate(os.environ["FIREBASE_CREDENTIALS_PATH"])
firebase_admin.initialize_app(cred)
```

`initialize_app` must be called exactly once per process. Wrap it in a singleton (check `firebase_admin._apps` or use a module-level guard) — calling it twice raises `ValueError: The default Firebase app already exists`.

The one practical fact for today: the service-account JSON is a god-mode credential; gitignore it, env-var the path, init the SDK once.

*Reference: <https://firebase.google.com/docs/admin/setup>*

### Why the Server Never Handles Raw OAuth Callbacks

If you have ever implemented "Sign in with Google" without Firebase, you remember the dance: register a redirect URI, accept `?code=...` on a callback endpoint, exchange the code for an access token over HTTPS to Google's token endpoint, fetch the userinfo, mint your own session. Multiply by every provider you support. Multiply again by mobile vs web vs deep-link redirect quirks.

Firebase moves all of that *into the client SDK + Firebase backend*. The Unity Firebase SDK handles the Google/Facebook OAuth flow on the device, sends the OAuth credential to Firebase's servers, and Firebase exchanges it for a Firebase ID token. Your FastAPI server has zero OAuth code, zero redirect URIs registered with Google or Facebook, zero `client_secret`s in its config.

This matters for your design:
- You will not implement `/auth/google/callback`. There is no such route.
- You will not store Google/Facebook `client_secret`s on your server. They live in the Firebase project config.
- The only auth endpoint pattern you implement is "verify the bearer token attached to this request". Day 15 is exactly that.

The one practical fact for today: every protected endpoint on your backend follows the *same* pattern (verify bearer JWT) regardless of how the user signed in. You will write that pattern once, on Day 15.

*Reference: <https://firebase.google.com/docs/auth/admin/verify-id-tokens>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run Firebase Auth setup for real game backends — not a second teaching pass on the theory above.

- **Service-account JSON is treated as a god-mode secret — `.gitignore` it before you even download it.** That single file can mint tokens for any user, delete the project, and read every account. One leaked commit later you're rotating the entire project. Path-via-env-var, file out of the repo tree, full stop.
- **`firebase_admin.initialize_app(cred)` is called exactly once per process — wrap it in a singleton guard or do it in `lifespan`.** Double-init raises and crashes the worker; tests in particular will repeatedly import your module and hit it. The check is one line: `if not firebase_admin._apps: initialize_app(...)`.
- **Don't try to support a custom user/password flow alongside Firebase — pick one.** The moment you write your own `/register` endpoint that bcrypts a password, you've lost Firebase's reset/MFA/breach-detection machinery and gained a parallel user system. Either Firebase owns auth or it doesn't.
- **Provider config (Google `client_secret`, Facebook `app_secret`) lives in Firebase's console, never in your server's env or repo.** Firebase brokers the OAuth dance specifically so your server doesn't touch those secrets. If you find yourself pasting an OAuth `client_secret` into `.env`, you're rebuilding what Firebase already gave you.
- **`audience` and `issuer` checks are what stop cross-project replay — never disable them.** The Admin SDK does both automatically; the danger is when someone reaches for a generic JWT library "just to inspect a token" and forgets the checks. Use the SDK, not raw PyJWT, for production verification.

## Exercises

### 1. Recognize — Auth flow diagram
- **Task:** Draw on paper (or any diagramming tool) the full sequence: Unity client → Firebase JS/SDK → Google/FB OAuth → Firebase issues ID token → client calls FastAPI with `Authorization: Bearer <id_token>` → FastAPI Admin SDK verifies token → protected resource. Save image as `notes/day-14-auth-flow.png`.
- **Definition of Done:** Image saved; learner can narrate it in 90 seconds.
- **Acceptance Criteria:**
  - [ ] Diagram shows where each secret lives (provider client_id/secret on Firebase side, service account JSON on server side).
  - [ ] Diagram shows that the server never sees the user's password or OAuth tokens, only Firebase ID tokens.
  - [ ] Diagram names which arrow carries the JWT and which carries the OAuth code.

### 2. Reproduce — Firebase project + Admin SDK install
- **Task:** Create a Firebase project. Enable Email/Password, Google, Facebook providers in console. Generate a service account JSON, save to `secrets/firebase-admin.json` (and add to `.gitignore` immediately). `pip install firebase-admin`. In `app/auth/firebase.py`, initialize the Admin SDK with `credentials.Certificate(path)`.
- **Definition of Done:** Importing `app.auth.firebase` succeeds; `firebase_admin.get_app()` returns the default app.
- **Acceptance Criteria:**
  - [ ] `secrets/firebase-admin.json` is in `.gitignore`.
  - [ ] Admin SDK init is wrapped in a singleton (no double-init).
  - [ ] Path to service account JSON is read from env var `FIREBASE_CREDENTIALS_PATH`.

## Self-Check

- Show the diagram to a non-technical friend; they should grasp the high-level "Firebase issues a ticket, server checks the ticket".
