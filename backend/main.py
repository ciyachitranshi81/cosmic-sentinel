
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.monitoring_service import monitoring_service

PROJECT_ROOT = Path(__file__).resolve().parents[1]

app = FastAPI(
    title="COSMIC SENTINEL",
    description="System Telemetry and Anomaly Detection Dashboard",
    version="1.0.0"
)


@app.on_event("startup")
def start_monitoring():
    monitoring_service.start()


@app.get("/api/status")
def home():
    return {
        "project": "COSMIC SENTINEL",
        "status": "Backend Online",
        "message": "Monitoring service is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/telemetry")
def get_telemetry():
    return monitoring_service.get_data()["telemetry"]


@app.get("/api/detection")
def get_detection():
    return monitoring_service.get_data()["detection"]


@app.get("/api/monitoring")
def get_monitoring():
    return monitoring_service.get_data()


FRONTEND_DIR = PROJECT_ROOT / "frontend"

app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)
