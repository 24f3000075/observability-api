from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
from uuid import uuid4
import time

EMAIL = "24f3000075@ds.study.iitm.ac.in"

app = FastAPI()

START_TIME = time.time()

REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

LOGS = deque(maxlen=1000)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    REQUESTS.inc()

    rid = str(uuid4())

    entry = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": rid,
    }

    LOGS.append(entry)

    response = await call_next(request)
    response.headers["X-Request-ID"] = rid
    return response


@app.get("/work")
def work(n: int):
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
def logs_tail(limit: int = 10):
    return list(LOGS)[-limit:]