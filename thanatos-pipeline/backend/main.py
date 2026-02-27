import logging
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from .api import router

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
)

app = FastAPI(title="Thanatos Uprising - UCS")

app.include_router(router)

FRONTEND_DIR = os.path.abspath("./frontend")

app.mount("/static", StaticFiles(directory=f"{FRONTEND_DIR}/static"), name="static")


@app.get("/")
async def serve_dashboard():
    return FileResponse(f"{FRONTEND_DIR}/index.html")