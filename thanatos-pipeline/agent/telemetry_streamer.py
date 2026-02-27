import asyncio
import websockets
import psutil
import json
import socket
from datetime import datetime
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("thanatos.agent")

BACKEND_WS = os.getenv("BACKEND_WS_URL", "ws://localhost:8000/ws/telemetry")


def collect_telemetry():
    return {
        "cpu_usage": psutil.cpu_percent(interval=1),
        "memory_usage": psutil.virtual_memory().percent,
        "running_processes": [p.info["name"] for p in psutil.process_iter(["name"]) if p.info["name"]],
        "network_activity": {
            "bytes_sent": psutil.net_io_counters().bytes_sent,
            "bytes_recv": psutil.net_io_counters().bytes_recv
        },
        "device_id": socket.gethostname(),
        "location": "trusted-location",
        "login_time": datetime.utcnow().isoformat()
    }


async def stream():
    while True:
        try:
            async with websockets.connect(BACKEND_WS) as websocket:
                logger.info("Connected to Thanatos backend")

                while True:
                    telemetry = collect_telemetry()
                    await websocket.send(json.dumps(telemetry))

                    response = await websocket.recv()
                    logger.info(f"Risk Analysis: {response}")

                    await asyncio.sleep(5)

        except Exception as e:
            logger.error(f"Connection failed: {e}")
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(stream())