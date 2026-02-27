from pydantic import BaseModel, Field
from typing import List, Dict
from datetime import datetime


class TelemetryInput(BaseModel):
    cpu_usage: float = Field(..., ge=0, le=100)
    memory_usage: float = Field(..., ge=0, le=100)
    running_processes: List[str]
    network_activity: Dict[str, float]
    device_id: str
    location: str
    login_time: datetime


class RiskResponse(BaseModel):
    risk_score: int
    threat_type: str
    explanation: str
    recommended_action: str
    zero_trust_flags: List[str]