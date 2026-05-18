# Day 25 — Configuration and Secrets

> Plan index: [plan.md](../plan.md) · Tracker: [tracker.md](../tracker.md)
> Previous: [Day 24 — CORS, Rate Limiting, Body Size, Security Headers](./day-24-cors-rate-limit-headers.md) · Next: [Day 26 — Dockerize the Stack with docker-compose](./day-26-docker-compose.md)

**Phase:** 4 — Production Hardening

**Measurable goal:** All runtime configuration is centralized in a `Settings` class loaded by `pydantic-settings`, with env-file support for dev and env-var-only for prod. No secrets in code or git.

## Background Theory

> Read this section through end-to-end. It is written to teach the concept, not to point you at a source. References at the end of each section are optional further reading — you should NOT need to open them to do today's exercises.

### `pydantic-settings` for Typed Config

`pydantic-settings` is a small library on top of Pydantic that lets you describe your runtime configuration as a typed class. You declare fields, their types, and default values; the library reads matching environment variables, parses them into the right Python types, and hands you a validated object. It is the Python answer to .NET's `IOptions<T>` pattern or Spring Boot's `@ConfigurationProperties` — config is a strongly-typed object, not a bag of strings you read with `os.environ["FOO"]`.

```python
# app/config.py
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str
    redis_url: str = "redis://localhost:6379/0"
    time_token_secret: str = Field(min_length=32)
    cors_allow_origins: list[str] = []
    log_level: str = "INFO"

@lru_cache
def get_settings() -> Settings:
    return Settings()  # reads env + .env on first call, cached forever
```

Two things that matter in practice. First, **types are enforced**: if `CORS_ALLOW_ORIGINS=https://a.com,https://b.com` arrives, Pydantic parses it into `list[str]` automatically. If `LOG_LEVEL=banana` violates a validator, the app refuses to start with a clear error — fail-fast, exactly what you want from a config layer. Second, **`@lru_cache` on `get_settings()`** turns it into a process-wide singleton, perfect for FastAPI's `Depends(get_settings)` injection.

The one practical fact for today: never read `os.environ` directly in business code. Every read goes through `get_settings()` so types and validation are guaranteed.

*Reference: <https://docs.pydantic.dev/latest/concepts/pydantic_settings/>*

### The 12-Factor Config Principle

"12-factor" is a checklist for cloud-native apps published by Heroku in 2011. Factor III — Config — has one rule: **strict separation of config from code**. Anything that varies between environments (dev, staging, prod) is config. Anything that does not is code. Config lives in environment variables, not in checked-in files, not in language-specific config classes hardcoded with values.

Why env vars specifically? They are language-agnostic, OS-level, easy to inject from any orchestrator (Docker, Kubernetes, systemd, a CI runner), and crucially they do not get committed to git. A Unity dev's instinct might be to drop everything into `appsettings.json` and ship it — that pattern fails the moment "the prod database URL" needs to differ from "the dev database URL" without a rebuild.

The litmus test: could you open-source this repository tomorrow without leaking anything sensitive? If yes, your config separation is right. If a `DATABASE_URL=postgres://user:pw@host/db` line lives anywhere in the tree, you've failed the test.

The one practical fact for today: same artifact (Docker image, git tag) deploys to dev and prod; only the env vars differ.

*Reference: <https://12factor.net/config>*

### Secret Hygiene

A "secret" is any string whose disclosure causes harm: DB passwords, signing keys, API tokens, service-account JSON. Hygiene rules — none surprising, all violated constantly:

1. **Never in git.** Add `.env` to `.gitignore` *before* you ever create the file. If a secret has been committed, rotating it is mandatory; `git rm` does not erase history.
2. **Never in logs.** A `logger.info(f"loaded settings: {settings}")` line is how secrets end up in CloudWatch forever. Pydantic helps: define `__repr__` on `Settings` to redact, or use `SecretStr` for fields so they print as `**********`.
3. **Never in error messages.** A 500 response with the full DB connection string in the traceback is a real outage pattern. Generic error messages to clients; detail goes to internal logs (with secrets stripped).
4. **Never echoed by the shell.** `echo $DATABASE_URL` in a screen-share is the classic. Treat your terminal history as semi-public.

```python
from pydantic import SecretStr

class Settings(BaseSettings):
    time_token_secret: SecretStr  # repr is "**********", .get_secret_value() to read
```

The one practical fact for today: assume any string you log will eventually be read by someone you don't trust. Plan accordingly.

*Reference: <https://12factor.net/config>*

### Local `.env` for Dev, Env Vars for Prod

In development, typing `DATABASE_URL=... REDIS_URL=... uvicorn app.main:app` every time is hostile. The convention is a `.env` file at the project root that `pydantic-settings` auto-loads on import. It is dev-only — never committed, never shipped, and never read in production.

```
# .env (dev only, gitignored)
DATABASE_URL=postgresql+asyncpg://dev:dev@localhost:5432/game_dev
REDIS_URL=redis://localhost:6379/0
TIME_TOKEN_SECRET=dev-secret-32-chars-minimum-aaaaaaa
LOG_LEVEL=DEBUG
```

Alongside it, commit a `.env.example` with the same keys but **placeholder** values. New devs copy it to `.env` and fill in their own values; the file doubles as documentation of what config the app needs.

In production, you do **not** ship a `.env`. Env vars come from the orchestrator: `docker compose` reads them from the host's environment or a secrets file the host owns; cloud platforms (Fly, Render, Railway, ECS) have their own secret store; on a bare VM you might use `systemd`'s `EnvironmentFile=` pointing at a root-owned file under `/etc/`. The application code does not care which — `pydantic-settings` reads `os.environ` either way.

The one practical fact for today: `.env` is a dev convenience; in prod, the platform owns the secrets and injects them as env vars before the process starts.

*Reference: <https://docs.pydantic.dev/latest/concepts/pydantic_settings/#dotenv-env-support>*

## Best Practices

> Senior staff voice. Compressed judgment on how we usually run typed config and secrets in real FastAPI services — not a second teaching pass on the theory above.

- **`os.environ[...]` is banned in business code. Every read goes through `get_settings()`.** Direct env-var reads bypass typing, validation, and the singleton — and they hide which settings the app actually needs. One `Settings` class is the authoritative inventory; grep against it during a security review and you've covered the config surface.
- **`.env` is in `.gitignore` *before* the file is first created, and `.env.example` is the committed contract.** "I'll add it to gitignore later" is how the prod DB password ends up in commit `7b3a9c`. The example file doubles as onboarding docs and as the schema check ("you missed `TIME_TOKEN_SECRET` in your local env").
- **`SecretStr` for every field that could appear in a log line — DB URL, JWT secret, API tokens.** The default `Settings.__repr__` will gladly print everything; `SecretStr` makes it `**********` and forces an explicit `.get_secret_value()` at the point of use. The extra friction is the feature.
- **Fail-fast at startup if a required setting is missing — never default to a dev value silently.** Pydantic raises `ValidationError` on import; let it bubble up. The alternative ("if not set, default to `dev-secret`") is how a staging deploy talks to dev DB.
- **One artefact (Docker image, git SHA) deploys everywhere; only env vars differ.** If `DEBUG=true` lives in code, you have two artefacts and twice the test surface. The 12-factor rule is the one rule worth defending: same image runs in dev, staging, prod, with config injected per environment.

## Exercises

### 1. Reproduce — Centralized Settings
- **Task:** Create `app/config.py` with `class Settings(BaseSettings)` covering DATABASE_URL, REDIS_URL, FIREBASE_CREDENTIALS_PATH, TIME_TOKEN_SECRET, CORS_ALLOW_ORIGINS, LOG_LEVEL. Load via `lru_cache`d `get_settings()`.
- **Definition of Done:** All previous direct `os.environ` reads replaced by `get_settings()`.
- **Acceptance Criteria:**
  - [ ] Type-checked: numeric envs parsed as int, list envs as list.
  - [ ] App startup fails fast with a readable error if a required setting is missing.
  - [ ] `.env` works for dev; `.env` is in `.gitignore`.

### 2. Reapply — Audit for leaks
- **Task:** Grep your codebase for any literal secret. Run app with `LOG_LEVEL=DEBUG` and inspect logs for accidental secret prints. Document audit results in `notes/day-25.md`.
- **Definition of Done:** Audit notes show what was checked and what was found.
- **Acceptance Criteria:**
  - [ ] No literal credentials in any committed file.
  - [ ] No secret value in logs at any level.
  - [ ] `.env.example` exists with placeholder values for onboarding new devs.

## Self-Check

- Delete your `.env`, re-run app, observe fail-fast.
