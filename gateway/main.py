
import math
import os
import math
import os
import ssl
import httpx

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Header, Request

from gateway.registry import (
    init_db,
    get_device,
    verify_device_token
)

from gateway.policies import (
    load_profile,
    is_api_allowed,
    ProfileError
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the Device Registry on Gateway startup."""
    init_db()
    yield


app = FastAPI(
    title="IoT Edge Gateway",
    lifespan=lifespan
)

BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "https://backend:8000"
)

BACKEND_CA_CERT = os.getenv(
    "BACKEND_CA_CERT_PATH",
    "/run/tls/ca.crt"
)

BACKEND_TLS_CONTEXT = ssl.create_default_context(
    cafile=BACKEND_CA_CERT
)

BACKEND_TLS_CONTEXT.minimum_version = ssl.TLSVersion.TLSv1_3
BACKEND_TLS_CONTEXT.maximum_version = ssl.TLSVersion.TLSv1_3


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "gateway"
    }


@app.post("/forward")
async def forward(
    data: dict,
    request: Request,
    authorization: str | None = Header(default=None)
):
    """
    Authenticate an IoT device, evaluate its assigned profile,
    validate its telemetry and forward authorized data.
    """

    # 1. Validate device identifier.
    device_id = data.get("device_id")

    if not isinstance(device_id, str) or not device_id.strip():
        raise HTTPException(
            status_code=400,
            detail="A valid device_id is required."
        )

    # 2. Extract Bearer token.
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials."
        )

    scheme, separator, token = authorization.partition(" ")

    if (
        not separator
        or scheme.lower() != "bearer"
        or not token
        or token.strip() != token
        or " " in token
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials."
        )

    # 3. Verify device registration and credential.
    if not verify_device_token(device_id, token):
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials."
        )

    device = get_device(device_id)

    if not device or device["status"] != "active":
        raise HTTPException(
            status_code=401,
            detail="Invalid device credentials."
        )

    # 4. Load the assigned profile.
    try:
        profile = load_profile(device["profile_id"])

    except ProfileError:
        # Fail closed if policy configuration is missing or invalid.
        raise HTTPException(
            status_code=503,
            detail="Device authorization policy unavailable."
        )

    # 5. Ensure the device type matches its assigned profile.
    if profile["device_type"] != device["device_type"]:
        raise HTTPException(
            status_code=403,
            detail="Device profile mismatch."
        )

    # 6. Evaluate application-level API permissions.
    if not is_api_allowed(
        profile,
        request.method,
        request.url.path
    ):
        raise HTTPException(
            status_code=403,
            detail="Operation not permitted by device profile."
        )

    # 7. Validate telemetry.
    temperature = data.get("temperature")

    if (
        isinstance(temperature, bool)
        or not isinstance(temperature, (int, float))
        or not math.isfinite(temperature)
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid temperature measurement."
        )

    if data.get("sensor_type") != "temperature":
        raise HTTPException(
            status_code=400,
            detail="Unsupported sensor type."
        )

    # 8. Forward authorized telemetry to Backend.
    print(f"Authorized device: {device_id}")
    print(f"Received measurement: {temperature}")

    try:
        async with httpx.AsyncClient(
            timeout=5.0,
            verify=BACKEND_TLS_CONTEXT
    ) as client:

            response = await client.post(
                f"{BACKEND_URL}/ingest",
                json=data
            )

            response.raise_for_status()

            backend_response = response.json()

        return {
            "status": "forwarded",
            "device_id": device_id,
            "authorization": "allowed",
            "backend_response": backend_response
        }

    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Backend communication failed: {error}"
        )
