import time
import json
import asyncio
from datetime import datetime
from typing import List
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.models import Alert, AlertResponse, Stats, EngineCommand


alerts: List[AlertResponse] = []
alert_id_counter = 0
sse_clients: list = []

stats_data = {
    "packets_total": 0,
    "alerts_total": 0,
    "uptime_seconds": 0,
    "engine_running": False,
    "start_time": time.time(),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    stats_data["start_time"] = time.time()
    yield


app = FastAPI(title="ThreatSentinel API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "2.0.0"}


@app.post("/api/alerts", status_code=201)
def create_alert(alert: Alert):
    global alert_id_counter
    alert_id_counter += 1
    ts = alert.timestamp or time.time()
    alert_resp = AlertResponse(
        id=alert_id_counter,
        type=alert.type,
        src_ip=alert.src_ip,
        port=alert.port,
        service=alert.service,
        metric=alert.metric,
        current=alert.current,
        baseline=alert.baseline,
        ratio=alert.ratio,
        count=alert.count,
        detail=alert.detail,
        severity=alert.severity,
        technique=alert.technique,
        timestamp=ts,
        time=datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"),
    )
    alerts.append(alert_resp)
    if len(alerts) > 1000:
        alerts.pop(0)
    stats_data["alerts_total"] += 1

    for q in sse_clients:
        q.put_nowait(alert_resp)

    return alert_resp


@app.get("/api/alerts", response_model=List[AlertResponse])
def get_alerts(limit: int = 50, skip: int = 0):
    return list(reversed(alerts))[skip:skip + limit]


@app.get("/api/alerts/stream")
def stream_alerts(request: Request):
    async def event_generator():
        q = asyncio.Queue()
        sse_clients.append(q)
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    alert = await asyncio.wait_for(q.get(), timeout=30)
                    yield f"data: {json.dumps(alert.model_dump())}\n\n"
                except asyncio.TimeoutError:
                    yield f": keepalive\n\n"
        finally:
            sse_clients.remove(q)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.get("/api/stats", response_model=Stats)
def get_stats():
    return Stats(
        packets_total=stats_data["packets_total"],
        alerts_total=stats_data["alerts_total"],
        uptime_seconds=int(time.time() - stats_data["start_time"]),
        engine_running=stats_data["engine_running"],
    )


@app.post("/api/engine/control")
def engine_control(cmd: EngineCommand):
    action = cmd.action
    if action == "start":
        stats_data["engine_running"] = True
        return {"status": "started"}
    elif action == "stop":
        stats_data["engine_running"] = False
        return {"status": "stopped"}
    elif action == "status":
        return {"running": stats_data["engine_running"]}
    raise HTTPException(400, f"Unknown action: {action}")


@app.get("/api/stats/stream")
def stream_stats(request: Request):
    async def event_generator():
        while True:
            if await request.is_disconnected():
                break
            stats = Stats(
                packets_total=stats_data["packets_total"],
                alerts_total=stats_data["alerts_total"],
                uptime_seconds=int(time.time() - stats_data["start_time"]),
                engine_running=stats_data["engine_running"],
            )
            yield f"data: {json.dumps(stats.model_dump())}\n\n"
            await asyncio.sleep(2)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
