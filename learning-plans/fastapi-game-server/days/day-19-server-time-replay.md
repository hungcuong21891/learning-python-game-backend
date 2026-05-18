# Day 19 — Server Time Endpoint and Replay Protection

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 18 — Save Storage Validation and Conflict Handling](./day-18-save-conflict-handling.md) · Next: [Day 20 — Redis Intro](./day-20-redis-intro.md)

**Phase:** 3 — Game Backend Features

**Measurable goal:** `GET /time` returns server UTC time plus a short-lived signed token the client can echo on time-sensitive requests; verifying the token rejects skewed/replayed timestamps.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### Why Client Time Is Untrusted

Anything the client sends is attacker-controlled. That includes the system clock. In Unity you have probably hit this from the other side: a player rolls back their device clock to claim a daily reward twice, or rolls it forward to skip a cooldown. The client-side `DateTime.UtcNow` is a number a determined player can change at will — even on a non-jailbroken phone, NTP can be disabled and the clock nudged manually.

For the same reason, you cannot let a score-submission packet say "I scored 9999 at timestamp T" and trust T. If T is the player's clock, they can replay yesterday's winning packet, or fake a "fast" run by lying about start/end times. The fix is to make the *server* the only source of truth for time, and force the client to ask the server for a fresh stamp before doing anything time-sensitive.

The pattern is: client calls `GET /time` → server returns its UTC time *plus a token* → client must echo that token on the next sensitive request (e.g., `POST /scores`) → server checks the token is fresh and unforged. If the token is missing or stale, the request is rejected with 401/400. The token replaces "trust the client clock" with "the server told you what time it was a moment ago, prove it".

The one practical fact for today: never compute trust decisions from a timestamp the client supplied; always echo back something the server signed.

*Reference: <https://en.wikipedia.org/wiki/Anti-cheat_software>*

### HMAC for Signing Short Payloads

HMAC ("Hash-based Message Authentication Code") is the standard primitive for "I want to prove this short string came from someone who knows the shared secret, and has not been tampered with". It takes `(secret_key, message)` and produces a fixed-length tag, typically a hex string. Anyone with the same secret can recompute the tag from the message and compare; anyone without the secret cannot forge a valid tag.

In .NET you would reach for `System.Security.Cryptography.HMACSHA256`. Python ships the same thing in `hmac` from the stdlib:

```python
import hmac, hashlib

SECRET = b"super-secret-server-only-key"

def sign(message: str) -> str:
    return hmac.new(SECRET, message.encode(), hashlib.sha256).hexdigest()

def verify(message: str, tag: str) -> bool:
    expected = sign(message)
    return hmac.compare_digest(expected, tag)   # constant-time compare
```

Two rules: (1) the secret never leaves the server — load it from an env var, never bake it into a client build; (2) when comparing tags, use `hmac.compare_digest`, not `==`. Plain `==` short-circuits on the first mismatched byte and leaks timing info that lets attackers recover the tag a byte at a time. `compare_digest` runs in constant time regardless of where the mismatch is.

The one practical fact for today: HMAC = `(secret, message) -> tag`; verification is "recompute the tag and constant-time compare".

*Reference: <https://docs.python.org/3/library/hmac.html>*

### Token Shape, Skew Window, Monotonicity

A minimal time token is just `"<unix_ts>.<hmac_hex>"`, where the HMAC is computed over the unix timestamp string with the server secret. The client cannot change the timestamp without invalidating the tag, and cannot forge a new tag without the secret.

```python
import time, hmac, hashlib

def issue_token() -> str:
    ts = str(int(time.time()))
    tag = hmac.new(SECRET, ts.encode(), hashlib.sha256).hexdigest()
    return f"{ts}.{tag}"

def verify_token(token: str, max_skew_s: int = 30) -> bool:
    try:
        ts_str, tag = token.split(".", 1)
        expected = hmac.new(SECRET, ts_str.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, tag):
            return False
        ts = int(ts_str)
    except (ValueError, AttributeError):
        return False
    now = int(time.time())
    return 0 <= (now - ts) <= max_skew_s
```

The **skew window** is how long a token stays valid — typically 15–60 seconds. Too short and the user's network latency causes false rejections; too long and a stolen token is useful to an attacker for that long. 30 seconds is a reasonable starting point. Note we also reject tokens "from the future" (`now - ts < 0`) — those mean the client's clock disagrees with the server, which is exactly the scenario we are defending against.

**Monotonicity** is the next layer: even within the skew window, the same user should not be able to reuse the same token twice, or submit two scores with timestamps that go backwards. The simplest implementation is "remember the last accepted timestamp per user, reject anything `<=` it". This is what stops a replay attacker from grabbing one good token and pumping the same `POST /scores` ten times in 30 seconds.

The one practical fact for today: a time token is `ts.hmac`; verifying it means "tag matches AND `0 <= now - ts <= 30s` AND `ts > last_seen_ts_for_user`".

*Reference: Token-pattern lore is folkloric; this is the same shape as a stripped-down [JWT](https://datatracker.ietf.org/doc/html/rfc7519) with only an `iat` claim.*

### HMAC vs JWT Trade-off

JWT (JSON Web Token) is the same idea as our HMAC token but more elaborate: header + payload + signature, all base64-encoded, with conventions for expiry (`exp`), audience (`aud`), issuer (`iss`), and so on. We use JWTs in this course only for *Firebase ID tokens* — those are tokens Google issues to clients, that we receive and verify on the server.

For our own short-lived first-party tokens (the time token, replay tokens), full JWT is overkill. There is no audience to negotiate, no third party issuing them, no claims to share. A 70-byte `ts.hmac` does the same job with no extra library, no algorithm-confusion class of bugs (e.g., the infamous JWT `alg=none` vulnerability), and no surprise base64 padding. The trade-off:

| | HMAC token (`ts.hmac`) | JWT |
|---|---|---|
| Library | `hmac` (stdlib) | `pyjwt` or similar |
| Payload | unix ts only | arbitrary JSON claims |
| Audience | first-party only | designed for cross-service |
| Failure modes | tampered tag, stale ts | + alg confusion, kid confusion, exp parse bugs |
| Use when | server signs short notes for itself | sharing identity across services |

Rule of thumb: if the same process that signs the token also verifies it, plain HMAC is fine. If the verifier is a different service, or you need standard claims, reach for JWT.

The one practical fact for today: we are signing "for ourselves", so plain HMAC is the right tool.

*Reference: <https://datatracker.ietf.org/doc/html/rfc7519>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run server-signed time tokens and replay protection in real game backends — not a second teaching pass on the theory above.

- **Never trust a timestamp the client sent — always echo back something the server signed.** Cooldowns, replay protection, daily rewards: any feature whose correctness depends on time must take its time from the server. The instant you `if request.client_time > last_seen: ...`, the cheaters win.
- **`hmac.compare_digest` always; plain `==` never.** Equality short-circuits on the first mismatched byte, leaking timing info that lets attackers recover a tag byte-by-byte over millions of requests. `compare_digest` runs in constant time. The cost is zero; the bug it prevents is "explain to security why our HMAC was effectively a checksum".
- **30-second skew window is the default starting point — 15 s minimum, 60 s ceiling.** Below 15 s and mobile networks false-reject legitimate users; above 60 s and a stolen token has more value than it should. Tune from telemetry, not from intuition.
- **Plain `ts.hmac` for first-party tokens; reach for JWT only when crossing service boundaries.** Full JWT carries a tail of historical CVEs (alg=none, kid confusion, exp parse bugs). When the signer and verifier are the same process, the minimal form is safer and shorter.
- **Server secret lives in env, never in the repo, and rotates with a versioned key id.** A leaked HMAC secret means every token ever issued is now forgeable until you rotate — and rotation without a `kid` prefix means a flag day. Plan the rotation path on day one so it doesn't become an incident later.

## Exercises

### 1. Reproduce — Signed time token
- **Task:** Implement `GET /time` returning `{"server_time": "<iso>", "token": "<unix_ts>.<hmac_hex>"}`. Add a helper `verify_time_token(token: str, max_skew_s: int = 30) -> bool`.
- **Definition of Done:** Token issued at T verifies up to T+30s, fails after.
- **Acceptance Criteria:**
  - [ ] HMAC uses a server secret read from env (`TIME_TOKEN_SECRET`).
  - [ ] `verify_time_token` returns False for tampered timestamp.
  - [ ] `verify_time_token` returns False for token older than `max_skew_s`.

### 2. Reapply — Apply to score submission
- **Task:** Modify `POST /scores` to require an `X-Time-Token` header. Reject requests without a valid one (401 or 400 — your choice, document).
- **Definition of Done:** Submission with stale token rejected; with fresh token accepted.
- **Acceptance Criteria:**
  - [ ] Header missing → rejected with explicit error message.
  - [ ] Header tampered → rejected.
  - [ ] Two submissions with the SAME token in quick succession — decide and document: allowed or rejected? (Pick one and write the rule in `notes/day-19.md`.)

## Self-Check

- Hit `/time`, wait 1 minute, try to use the token on `/scores`. Expect rejection.
