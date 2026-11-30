# Secure IoT Gateway

A Zero Trust IoT Edge Gateway with Post-Quantum Cryptography (PQC).

## 1. Project Overview

This project aims to design and implement a secure IoT architecture based on Zero Trust principles and Post-Quantum Cryptography.

An Edge Gateway acts as the intermediate component between IoT devices and backend services. It will provide device authentication, access control and cryptographic operations.

Current milestone: Stage 1 - Infrastructure Implementation and Validation.

## 2. Architecture

The infrastructure consists of three services:

- **IoT Device:** Simulates a temperature sensor.
- **Edge Gateway:** Receives sensor measurements and forwards them to the backend.
- **Backend:** Receives and processes measurements.

## 3. Technologies

- Ubuntu Server
- Docker and Docker Compose
- Python 3.12
- FastAPI
- Uvicorn
- Linux networking


## 4. Running the Project

### Prerequisites

Make sure the following tools are installed:

- Ubuntu Server or another Linux distribution
- Docker Engine
- Docker Compose

### 4.1 Clone the Repository

```bash
git clone https://github.com/NickDelig/secure-iot-gateway.git
cd secure-iot-gateway
```

### 4.2 Build and Start the Containers

```bash
sudo docker compose up -d --build
```

### 4.3 Check Container Status

```bash
sudo docker compose ps
```

The following services should be running:

- `iot-device-1`
- `gateway`
- `backend`

### 4.4 Check Service Health

Check the Gateway:

```bash
sudo docker compose exec gateway python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/health').read().decode())"
```

Check the Backend:

```bash
sudo docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/health').read().decode())"
```

Both services should return a healthy response.

### 4.5 Monitor the Logs

Monitor the IoT Device:

```bash
sudo docker compose logs -f iot-device-1
```

Monitor the Gateway and Backend:

```bash
sudo docker compose logs -f gateway backend
```

The IoT Device should periodically send temperature measurements through the Gateway to the Backend.

Press `Ctrl + C` to stop viewing the logs.

### 4.6 Stop the Project

```bash
sudo docker compose down
```

## 5. Security Measures

The current implementation includes:

- Network segmentation using separate Docker bridge networks.
- Restricted communication between IoT devices and backend services.
- Gateway-based communication between the IoT and backend networks.
- Non-root execution of containers.
- Read-only container filesystems.
- Dropped Linux capabilities.
- No-new-privileges security option.

## 6. Current Status

Stage 1 - Infrastructure Implementation and Validation: Completed.

The communication flow between the IoT Device, Gateway and Backend
has been successfully tested. Network segmentation and container
security configurations have also been validated.

## 7. Future Work

- Device identity and registration.
- Post-Quantum Cryptography integration using ML-KEM and ML-DSA.
- Zero Trust authentication and authorization.
- Device-specific access policies.
- Security and performance evaluation.


### Network Segmentation

| Network | Subnet | Components |
|---|---|---|
| IoT Network | 10.10.10.0/24 | IoT Device, Gateway |
| Backend Network | 10.10.30.0/24 | Gateway, Backend |

The Gateway is the only component connected to both networks. Direct communication between the IoT Device and Backend is blocked.


### Communication Flow

```text
IoT Device
10.10.10.10
     |
     v
Edge Gateway
10.10.10.2 / 10.10.30.2
     |
     v
Backend
10.10.30.10


