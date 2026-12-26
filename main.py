"""Ingestion and monitoring API. Run: uvicorn api.main:app"""
import os
import sqlite3
from datetime import datetime
from typing import Literal
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from src.config import DB_PATH
from src.database import connect
from src import performance as perf

app = FastAPI(title="Software analytics API")


def get_db():
    if not DB_PATH.exists():
        raise HTTPException(503, "Run python -m pipelines.run_all first")
    con = connect(DB_PATH)
    try:
        yield con
    finally:
        con.close()


def check_key(x_api_key: str | None = Header(None)):
    expected = os.getenv("API_KEY")
    if expected and x_api_key != expected:
        raise HTTPException(401, "Invalid API key")


class Event(BaseModel):
    event_id: int = Field(gt=0)
    session_id: int
    user_id: int
    feature_id: int | None = None
    event_name: Literal["session_start", "feature_used", "view_pricing", "start_checkout", "subscribe"]
    occurred_at: datetime


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/events", status_code=201, dependencies=[Depends(check_key)])
def add_event(e: Event, con=Depends(get_db)):
    values = (e.event_id, e.session_id, e.user_id, e.feature_id, e.event_name,
              e.occurred_at.strftime("%Y-%m-%d %H:%M:%S"))
    try:
        with con:
            con.execute("INSERT INTO events VALUES (?,?,?,?,?,?)", values)
    except sqlite3.IntegrityError as err:
        raise HTTPException(409, f"Rejected by the database: {err}")
    return {"event_id": e.event_id}


@app.get("/kpis/summary", dependencies=[Depends(check_key)])
def summary(con=Depends(get_db)):
    one = lambda sql: con.execute(sql).fetchone()[0]
    return {"users": one("SELECT COUNT(*) FROM users"),
            "sessions": one("SELECT COUNT(*) FROM sessions"),
            "error_rate_5xx": one("SELECT AVG(status_code>=500) FROM api_requests"),
            "availability": one("SELECT AVG(is_up) FROM health_checks")}


@app.get("/alerts", dependencies=[Depends(check_key)])
def alerts(since: datetime, con=Depends(get_db)):
    h = perf.hourly(con)
    flagged = h[perf.statistical_flags(h) & (h.hour >= since.replace(tzinfo=None))]
    return {"count": len(flagged), "alerts": [
        {"hour": r.hour.isoformat(), "requests": int(r.requests), "errors": int(r.errors),
         "p95_ms": round(float(r.p95_ms), 1)} for r in flagged.itertuples()]}
