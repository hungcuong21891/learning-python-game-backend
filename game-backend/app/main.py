from datetime import datetime, timezone
import sys
import logging
import time
from uuid import uuid4
from fastapi import  Depends, FastAPI
from app.routers import scores
from app.deps import request_id
APP_VERSION = "0.1.0"

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("api")

app = FastAPI()
app.include_router(scores.router)

@app.middleware("http")
async def add_process_time_header(request, call_next):
    rid = uuid4().hex
    request.state.rid = rid
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start_time) * 1000
    log.info("method=%s path=%s status=%d duration_ms=%.1f request_id=%s", request.method, request.url.path, response.status_code, duration_ms, rid)
    return response


@app.get("/health")
async def health(rid: str = Depends(request_id)):
    return {"status": "ok", "now": datetime.now(timezone.utc).isoformat(), "request_id": rid}


@app.get("/version")
async def version():
    return {
        "version": APP_VERSION,
        "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    }
