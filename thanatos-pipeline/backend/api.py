from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from .schemas import TelemetryInput
from .ai_processor import AIProcessor
import sqlite3
import json
import logging
import os

router = APIRouter()
logger = logging.getLogger("thanatos.api")

DB_PATH = os.getenv("SQLITE_DB_PATH", "./data/thanatos_logs.db")


def log_to_db(data: dict):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telemetry TEXT,
            risk_score INTEGER
        )
    """)

    cursor.execute(
        "INSERT INTO audit_logs (telemetry, risk_score) VALUES (?, ?)",
        (json.dumps(data["telemetry"]), data["risk_score"])
    )

    conn.commit()
    conn.close()


@router.post("/analyze")
async def analyze_telemetry(telemetry: TelemetryInput):
    try:
        result = await AIProcessor.analyze(telemetry.dict())

        log_to_db({
            "telemetry": telemetry.dict(),
            "risk_score": result["risk_score"]
        })

        return result
    except Exception as e:
        logger.error(f"API analyze failed: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")


@router.websocket("/ws/telemetry")
async def websocket_telemetry(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            data = await ws.receive_json()
            result = await AIProcessor.analyze(data)

            log_to_db({
                "telemetry": data,
                "risk_score": result["risk_score"]
            })

            await ws.send_json(result)

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")