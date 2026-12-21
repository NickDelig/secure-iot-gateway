
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/requirements.txt /tmp/backend.txt
COPY gateway/requirements.txt /tmp/gateway.txt
COPY iot_device/requirements.txt /tmp/iot.txt

RUN pip install --no-cache-dir \
    -r /tmp/backend.txt \
    -r /tmp/gateway.txt \
    -r /tmp/iot.txt

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /app/data \
    && chown appuser:appuser /app/data

COPY backend/ /app/backend/
COPY gateway/ /app/gateway/
COPY iot_device/ /app/iot_device/

USER appuser
