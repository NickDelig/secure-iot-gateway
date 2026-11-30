
from fastapi import FastAPI
from datetime import datetime, timezone

app = FastAPI(title="IoT Backend Server")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "backend"
    }


@app.post("/ingest")
def ingest(data: dict):
    print("Received IoT data:", data)

    return {
        "status": "received",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "received_data": data
    }
