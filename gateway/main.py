
from fastapi import FastAPI, HTTPException
import httpx
import os

app = FastAPI(title="IoT Edge Gateway")

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://backend:8000"
)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "gateway"
    }


@app.post("/forward")
async def forward(data: dict):

    print("Gateway received:", data)

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:

            response = await client.post(
                f"{BACKEND_URL}/ingest",
                json=data
            )

            response.raise_for_status()

            backend_response = response.json()

        return {
            "status": "forwarded",
            "backend_response": backend_response
        }

    except httpx.HTTPError as error:

        raise HTTPException(
            status_code=502,
            detail=f"Backend communication failed: {error}"
        )
