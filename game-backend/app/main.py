import contextlib
from datetime import datetime, timezone
import os
import sys
import logging
import time

from uuid import uuid4
from fastapi import Depends, FastAPI
from app.routers import scores, users
from app.deps import request_id
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

APP_VERSION = "0.1.0"

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("api")


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = create_async_engine(os.environ["DATABASE_URL"])
    app.state.SessionLocal = async_sessionmaker(
        bind=app.state.engine, expire_on_commit=False
    )
    yield
    await app.state.engine.dispose()

app = FastAPI(lifespan=lifespan)
app.include_router(scores.router)
app.include_router(users.router)


@app.middleware("http")
async def add_process_time_header(request, call_next):
    rid = uuid4().hex
    request.state.rid = rid
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start_time) * 1000
    log.info(
        "method=%s path=%s status=%d duration_ms=%.1f request_id=%s",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
        rid,
    )
    return response


@app.get("/health")
async def health(rid: str = Depends(request_id)):
    return {
        "status": "ok",
        "now": datetime.now(timezone.utc).isoformat(),
        "request_id": rid,
    }


@app.get("/version")
async def version():
    return {
        "version": APP_VERSION,
        "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    }
