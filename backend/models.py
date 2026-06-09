from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Alert(BaseModel):
    type: str
    src_ip: Optional[str] = None
    port: Optional[int] = None
    service: Optional[str] = None
    metric: Optional[str] = None
    current: Optional[float] = None
    baseline: Optional[float] = None
    ratio: Optional[float] = None
    count: Optional[int] = None
    ports: Optional[list] = None
    detail: Optional[str] = None
    severity: str = "medium"
    technique: Optional[str] = None
    timestamp: Optional[float] = None


class AlertResponse(BaseModel):
    id: int
    type: str
    src_ip: Optional[str] = None
    port: Optional[int] = None
    service: Optional[str] = None
    metric: Optional[str] = None
    current: Optional[float] = None
    baseline: Optional[float] = None
    ratio: Optional[float] = None
    count: Optional[int] = None
    detail: Optional[str] = None
    severity: str
    technique: Optional[str] = None
    timestamp: float
    time: str


class Stats(BaseModel):
    packets_total: int
    alerts_total: int
    uptime_seconds: int
    engine_running: bool


class EngineCommand(BaseModel):
    action: str
