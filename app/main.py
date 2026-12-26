from fastapi import FastAPI

from app.db import db_cursor
from app.routers.events import router as events_router
from app.routers.metrics import router as metrics_router

app = FastAPI(title="PulseMetrics", version="0.1.0")
app.include_router(events_router)
app.include_router(metrics_router)


@app.get("/health")
def health() -> dict[str, str]:
    with db_cursor() as cur:
        cur.execute("SELECT 1")
    return {"status": "ok"}
